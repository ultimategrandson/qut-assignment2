from werkzeug.security import check_password_hash
from dataclasses import dataclass
from enum import Enum

from . import mysql

# Login
@dataclass
class User:
    id: int
    name: int
    email: str
    username: str
    can_review_articles: bool # If true, User is allowed to review articles (see articles awaiting review)
    can_manage_articles: bool # If true, User is allowed to manage articles (add, remove, edit and approve)
    can_manage_users: bool # If true, User is allowed to edit users
    can_view_restricted: bool # If true, User is allowed to see restricted articles

def get_user_by_email(email: str):
    with mysql.connection.cursor() as cur:
        cur.execute(
            "SELECT user.id, user.name, user.email, user.username, user.password_hash, can_review_articles, can_manage_articles, can_manage_users, can_view_restricted, user_group.name AS group_name FROM user JOIN user_group ON user_group.id = user.user_group_id WHERE email = %s",
            (email,),
        )

        user = cur.fetchone()

        if user is None:
            return None, None

        return user["password_hash"], User(id=user["id"],
            name=user["name"],
            email=user["email"],
            username=user["username"],
            can_review_articles=user["can_review_articles"],
            can_manage_articles=user["can_manage_articles"],
            can_manage_users=user["can_manage_users"],
            can_view_restricted=user["can_view_restricted"])

def check_login(email: str, password: str):
    password_hash, user = get_user_by_email(email)

    if user and check_password_hash(password_hash, password):
        return user

    return None

# Collections
def get_collections():
    with mysql.connection.cursor() as cur:
        cur.execute("SELECT id, name FROM collection")
        return cur.fetchall()

# Articles
class ArticleStatus(Enum):
    PUBLIC = "public" # Available to view in-full to the public
    PRIVATE = "private" # Available to public upon request
    RESTRICTED = "restricted" # Restricted, a review has decided that the article should not be public
    REVIEW_REQUESTED = "review_requested" # A review has been requested
    PENDING_REVIEW = "pending_review" # A review is pending
    PENDING_APPROVAL = "pending_approval" # A review is pending approval after a review

    @property
    def label(self):
        return self.value.replace("_", " ").capitalize()

    @property
    def badge(self):
        return {
            ArticleStatus.PUBLIC: "success",
            ArticleStatus.PRIVATE: "secondary",
        }.get(self, "warning")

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

# Home page (filtering)
def _add_params(lst):
    return ", ".join(["%s"] * len(lst))

def _build_filter(collectionIds: list[int] | None,
                  statuses: list[ArticleStatus] | None,
                  metadataIds: list[int] | None):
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

    if len(query) == 0:
        return "", []

    return f" WHERE {query[:-5]}", params

def _get_articles(collectionIds: list[int] | None,
                 statuses: list[ArticleStatus] | None,
                 metadataIds: list[int] | None,
                 offset: int = 0,
                 count: int = 100):

    where, params = _build_filter(collectionIds, statuses, metadataIds)

    selectArticles = ("SELECT article.*, collection.name AS collection_name "
    "FROM article JOIN collection ON collection.id = article.collection_id")

    # Execute
    with mysql.connection.cursor() as articleCursor:
        # Articles
        articleCursor.execute(f"{selectArticles}{where} ORDER BY added_date DESC LIMIT %s OFFSET %s",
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
                     statuses: list[ArticleStatus] | None,
                     metadataIds: list[int] | None,
                     offset = 0, count = 100):
    return _get_articles(collectionIds, statuses, metadataIds, offset, count)

def get_article_count(collectionIds: list[int] | None,
                   statuses: list[ArticleStatus] | None,
                   metadataIds: list[int] | None) -> int:
    where, params = _build_filter(collectionIds, statuses, metadataIds)

    with mysql.connection.cursor() as cur:
        cur.execute(f"SELECT COUNT(*) AS total FROM article{where}", params)
        return cur.fetchone()["total"]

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