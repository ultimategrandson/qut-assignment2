from werkzeug.security import check_password_hash
from dataclasses import dataclass
from enum import Enum

from . import mysql

# Login
def get_user_by_email(email):
    with mysql.connection.cursor() as cur:
        cur.execute(
            "SELECT id, name, email, username, password_hash, user_group_id FROM user WHERE email = %s",
            (email,),
        )

        user = cur.fetchone()

        return user

def check_login(email, password):
    user = get_user_by_email(email)

    if user and check_password_hash(user["password_hash"], password):
        user.pop("password_hash")
        return user

    return None

# Collections
def get_collections():
    with mysql.connection.cursor() as cur:
        cur.execute("SELECT id, name FROM collection")
        return cur.fetchall()

# Articles
class ArticleStatus(Enum):
    PUBLIC = "public"
    REVIEW_REQUESTED = "review_requested"  
    PENDING_REVIEW = "pending_review"
    PENDING_APPROVAL = "pending_approval"
    PRIVATE = "private"

@dataclass
class MetadataItem:
    id: int
    type_id: int
    type_name: str
    value: str

@dataclass
class Article:
    id: int
    collection_id: int
    collection_name: str
    added_date: str
    article_date: str
    title: str
    description: str
    public_notes: str
    private_notes: str
    file_url: str
    status: ArticleStatus
    metadata: list[MetadataItem]

def _add_params(lst):
    return ", ".join(["%s"] * len(lst))

def _get_articles(collectionIds: list[int] | None, 
                 statuses: list[ArticleStatus] | None, 
                 metadataIds: list[int] | None,  
                 offset: int = 0, 
                 count: int = 100):

    # Build the filter
    query = ""
    params = []

    if collectionIds is not None:
        query += f"article.collection_id IN ({_add_params(collectionIds)}) AND "
        params += collectionIds

    if statuses is not None:
        query += f"article.status IN ({_add_params(statuses)}) AND "
        params += [s.value for s in statuses]

    if metadataIds is not None:
        query += ("article.id IN (SELECT article_metadata.article_id "
        "FROM article_metadata "
        f"WHERE article_metadata.metadata_id IN ({_add_params(metadataIds)})) AND ")
        
        params += metadataIds

    selectArticles = ("SELECT article.*, collection.name AS collection_name "
    "FROM article JOIN collection ON collection.id = article.collection_id")
    
    # Execute
    with mysql.connection.cursor() as articleCursor:
        # Articles
        if len(query) == 0:
            articleCursor.execute(f"{selectArticles} ORDER BY added_date DESC LIMIT %s OFFSET %s", 
                        (count, offset))
        else:
            articleCursor.execute(f"{selectArticles} WHERE {query[:-5]} " +
                        "ORDER BY added_date DESC LIMIT %s OFFSET %s", 
                        params + [count, offset])

        page: list[Article] = []
        
        for row in articleCursor:
            page.append(Article(
                row["id"],
                row["collection_id"],
                row["collection_name"],
                row["added_date"],
                row["article_date"],
                row["title"],
                row["description"],
                row["public_notes"],
                row["private_notes"],
                row["file_attachment"],
                ArticleStatus(row["status"]),
                get_article_metadata(row["id"])
            ))

        return page

def get_public_articles(collectionIds: list[int] | None, metadataIds: list[int] | None, 
                        offset = 0, count = 100):
    return _get_articles(collectionIds, (ArticleStatus.PUBLIC,), metadataIds, offset, count)

def get_all_articles(collectionIds: list[int] | None, 
                     statuses: list[int] | None, 
                     metadataIds: list[int] | None, 
                     offset = 0, count = 100):
    return _get_articles(collectionIds, statuses, metadataIds, offset, count)

# Metadata
def get_article_metadata(articleId: int):
    with mysql.connection.cursor() as metadataCursor:
        metadataCursor.execute("SELECT metadata.*, metadata_type.name AS type_name "
        "FROM article_metadata "
        "JOIN metadata ON metadata.id = article_metadata.metadata_id "
        "JOIN metadata_type ON metadata_type.id = metadata.metadata_type_id "
        "WHERE article_metadata.article_id = %s", (articleId,))

        md = []

        for row in metadataCursor:
            md.append(MetadataItem(
                id=row["id"],
                type_id=row["metadata_type_id"],
                type_name=row["type_name"],
                value=row["value"]
            ))

        return md

def get_metadata():
    with mysql.connection.cursor() as cur:
        cur.execute("SELECT metadata.id, metadata.metadata_type_id, metadata_type.name, "
                    "metadata.value "
                    "FROM metadata "
                    "JOIN metadata_type ON metadata_type.id = metadata.metadata_type_id "
                    "ORDER BY name, value")

        items = []
        for row in cur:
            items.append(MetadataItem(
                id=row["id"],
                type_id=row["metadata_type_id"],
                type_name=row["name"],
                value=row["value"]
            ))

    return items

#def get_metadata_types():
#    with mysql.connection.cursor() as cur:
#        cur.execute("SELECT id, name FROM metadata_type")
#        return cur.fetchall()