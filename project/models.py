from werkzeug.security import check_password_hash, generate_password_hash
from dataclasses import dataclass
from enum import Enum
from flask import session

from . import mysql

# Login
@dataclass
class User:
    id: int
    name: str
    email: str
    username: str
    can_review_articles: bool # If true, User is allowed to review articles (see articles awaiting review)
    can_manage_articles: bool # If true, User is allowed to manage articles (add, remove, edit and approve)
    can_manage_users: bool # If true, User is allowed to edit users
    can_view_restricted: bool # If true, User is allowed to see restricted articles
    can_request_review: bool # If true, User is able to request review on private articles

def get_user_by_email(email: str):
    with mysql.connection.cursor() as cur:
        cur.execute(
            "SELECT user.id, user.name, user.email, user.username, user.password_hash, can_review_articles, can_manage_articles, can_manage_users, can_view_restricted, can_request_review, user_group.name AS group_name FROM user JOIN user_group ON user_group.id = user.user_group_id WHERE email = %s",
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
            can_view_restricted=user["can_view_restricted"],
            can_request_review=user["can_request_review"])

def check_login(email: str, password: str):
    password_hash, user = get_user_by_email(email)

    if user and check_password_hash(password_hash, password):
        return user

    return None

def email_or_username_exists(email: str, username: str) -> bool:
    with mysql.connection.cursor() as cur:
        cur.execute(
            "SELECT id FROM `user` WHERE email = %s OR username = %s LIMIT 1",
            (email, username),
        )
        return cur.fetchone() is not None

def create_user(name: str, username: str, email: str, password: str, group_name: str = "Public") -> int:
    password_hash = generate_password_hash(password)
    with mysql.connection.cursor() as cur:
        cur.execute("SELECT id FROM user_group WHERE `name` = %s", (group_name,))
        group = cur.fetchone()
        if not group:
            raise ValueError(f"User group '{group_name}' was not found.")
        cur.execute(
            """INSERT INTO `user` (user_group_id, `name`, email, username, password_hash)
               VALUES (%s, %s, %s, %s, %s)""",
            (group["id"], name, email, username, password_hash),
        )
        user_id = cur.lastrowid
    mysql.connection.commit()
    return user_id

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
                   metadataIds: list[int] | None,
                   search_term: str | None = None) -> int:
    where, params = _build_filter(collectionIds, statuses, metadataIds)
    if search_term:
        clause = "(title LIKE %s OR description LIKE %s OR public_notes LIKE %s)"
        where = (where + " AND " if where else " WHERE ") + clause
        term = f"%{search_term}%"
        params += [term, term, term]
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

# Single article and assessment records
def get_article(article_id: int):
    with mysql.connection.cursor() as cur:
        cur.execute(
            """SELECT article.*, collection.name AS collection_name
               FROM article JOIN collection ON collection.id=article.collection_id
               WHERE article.id=%s""",
            (article_id,)
        )
        row = cur.fetchone()
    if not row:
        return None
    return Article(
        row["id"], row["collection_id"], row["collection_name"],
        row["added_date"], row["article_date"], row["title"],
        row["description"], row["public_notes"], row["private_notes"],
        row["file_attachment"], ArticleStatus(row["status"]),
        get_article_metadata(row["id"])
    )


def search_articles(collectionIds=None, statuses=None, metadataIds=None,
                    search_term=None, offset=0, count=100):
    where, params = _build_filter(collectionIds, statuses, metadataIds)
    if search_term:
        clause = "(article.title LIKE %s OR article.description LIKE %s OR article.public_notes LIKE %s)"
        if where:
            where += " AND " + clause
        else:
            where = " WHERE " + clause
        term = f"%{search_term}%"
        params += [term, term, term]
    sql = ("SELECT article.*, collection.name AS collection_name "
           "FROM article JOIN collection ON collection.id = article.collection_id")
    with mysql.connection.cursor() as cur:
        cur.execute(f"{sql}{where} ORDER BY added_date DESC LIMIT %s OFFSET %s",
                    params + [count, offset])
        result = []
        for row in cur.fetchall():
            result.append(Article(
                row["id"], row["collection_id"], row["collection_name"],
                row["added_date"], row["article_date"], row["title"],
                row["description"], row["public_notes"], row["private_notes"],
                row["file_attachment"], ArticleStatus(row["status"]),
                get_article_metadata(row["id"])
            ))
        return result


def create_article(collection_id, title, description, public_notes,
                   private_notes, file_attachment, article_date, metadata_ids):
    with mysql.connection.cursor() as cur:
        cur.execute(
            """INSERT INTO article
               (collection_id, title, description, public_notes, private_notes,
                file_attachment, article_date, status)
               VALUES (%s, %s, %s, %s, %s, %s, %s, 'review_requested')""",
            (collection_id, title, description, public_notes, private_notes,
             file_attachment, article_date or None)
        )
        article_id = cur.lastrowid
        for metadata_id in metadata_ids:
            cur.execute("INSERT INTO article_metadata (article_id, metadata_id) VALUES (%s, %s)",
                        (article_id, metadata_id))
    mysql.connection.commit()
    return article_id


def update_article(article_id, collection_id, title, description, public_notes,
                   private_notes, file_attachment, article_date, metadata_ids):
    with mysql.connection.cursor() as cur:
        cur.execute(
            """UPDATE article SET collection_id=%s, title=%s, description=%s,
               public_notes=%s, private_notes=%s, file_attachment=%s,
               article_date=%s WHERE id=%s""",
            (collection_id, title, description, public_notes, private_notes,
             file_attachment, article_date or None, article_id)
        )
        cur.execute("DELETE FROM article_metadata WHERE article_id=%s", (article_id,))
        for metadata_id in metadata_ids:
            cur.execute("INSERT INTO article_metadata (article_id, metadata_id) VALUES (%s, %s)",
                        (article_id, metadata_id))
    mysql.connection.commit()


def delete_article(article_id):
    with mysql.connection.cursor() as cur:
        cur.execute("DELETE FROM article WHERE id=%s", (article_id,))
    mysql.connection.commit()


def get_article_review(article_id):
    with mysql.connection.cursor() as cur:
        cur.execute("""SELECT article_review.*, user.name AS reviewer_name
                       FROM article_review JOIN user ON user.id=article_review.reviewed_by
                       WHERE article_id=%s""", (article_id,))
        return cur.fetchone()


def get_article_approval(article_id):
    with mysql.connection.cursor() as cur:
        cur.execute("""SELECT article_approval.*, user.name AS approver_name
                       FROM article_approval JOIN user ON user.id=article_approval.approved_by
                       WHERE article_id=%s""", (article_id,))
        return cur.fetchone()


def submit_article_review(article_id, reviewer_id, notes, is_public,
                          selected_metadata):
    current_ids = {item.id for item in get_article_metadata(article_id)}
    selected_ids = set(selected_metadata)
    with mysql.connection.cursor() as cur:
        cur.execute(
            """INSERT INTO article_review
               (article_id, reviewed_by, review_notes, is_public)
               VALUES (%s, %s, %s, %s)""",
            (article_id, reviewer_id, notes, is_public)
        )
        review_id = cur.lastrowid
        for metadata_id in selected_ids - current_ids:
            cur.execute("""INSERT INTO article_review_metadata
                           (article_review_id, metadata_id, `action`)
                           VALUES (%s, %s, 'add')""", (review_id, metadata_id))
        for metadata_id in current_ids - selected_ids:
            cur.execute("""INSERT INTO article_review_metadata
                           (article_review_id, metadata_id, `action`)
                           VALUES (%s, %s, 'delete')""", (review_id, metadata_id))
        cur.execute("UPDATE article SET status='pending_approval' WHERE id=%s", (article_id,))
    mysql.connection.commit()


def submit_article_approval(article_id, approver_id, notes, is_public,
                            collection_id, title, description, public_notes,
                            private_notes, file_attachment, article_date,
                            selected_metadata):
    with mysql.connection.cursor() as cur:
        review = get_article_review(article_id)
        if not review:
            raise ValueError("An article must be reviewed before approval.")
        cur.execute(
            """UPDATE article SET collection_id=%s, title=%s, description=%s,
               public_notes=%s, private_notes=%s, file_attachment=%s,
               article_date=%s, status=%s WHERE id=%s""",
            (collection_id, title, description, public_notes, private_notes,
             file_attachment, article_date or None,
             "public" if is_public else "private", article_id)
        )
        cur.execute("DELETE FROM article_metadata WHERE article_id=%s", (article_id,))
        for metadata_id in selected_metadata:
            cur.execute("INSERT INTO article_metadata (article_id, metadata_id) VALUES (%s, %s)",
                        (article_id, metadata_id))
        cur.execute(
            """INSERT INTO article_approval
               (article_id, approved_by, approval_notes, is_public)
               VALUES (%s, %s, %s, %s)""",
            (article_id, approver_id, notes, is_public)
        )
    mysql.connection.commit()


def get_reviewed_metadata_ids(article_id):
    current_ids = {item.id for item in get_article_metadata(article_id)}
    with mysql.connection.cursor() as cur:
        cur.execute(
            """SELECT metadata_id, `action` FROM article_review_metadata
               WHERE article_review_id=(SELECT id FROM article_review WHERE article_id=%s)""",
            (article_id,)
        )
        amendments = cur.fetchall()
    for amendment in amendments:
        if amendment["action"] == "add":
            current_ids.add(amendment["metadata_id"])
        elif amendment["action"] == "delete":
            current_ids.discard(amendment["metadata_id"])
    return sorted(current_ids)

### NOT IMPLEMENTED
# Actions
class UserSession:
    id: int | None
    username: str | None
    can_review_articles: bool
    can_manage_articles: bool
    can_manage_users: bool
    can_view_restricted: bool
    can_request_review: bool

    def __init__(self):
        self.id = session.get("user_id")
        self.username = session.get("user_name")
        self.can_review_articles = bool(session.get("can_review_articles"))
        self.can_manage_articles = bool(session.get("can_manage_articles"))
        self.can_manage_users = bool(session.get("can_manage_users"))
        self.can_view_restricted = bool(session.get("can_view_restricted"))
        self.can_request_review = bool(session.get("can_request_review"))

    @property
    def active(self):
        return self.id is not None

class Actions(Enum):
    EDIT = "edit" # This article can be edited by the user
    VIEW = "view" # The article can be viewed by the user
    DELETE = "delete" # The article can be deleted by the user
    REVIEW = "review" # The article can be reviewed by the user
    REQUEST_REVIEW = "request_review" # The user can request for a review
    APPROVE = "approve" # The article can be approved by the user

class Workflow:
    article: Article
    session: UserSession

    def __init__(self, article: Article, session: UserSession):
        self.article = article
        self.session = session

    def get_actions(self) -> list[Actions]:
        allowed: list[Actions] = []

        # Logged out user
        if not self.session.active:
            if self.article.status == ArticleStatus.PUBLIC:
                allowed.append(Actions.VIEW)

            return allowed

        # Logged in user
        if self.article.status == ArticleStatus.PUBLIC:
            allowed.append(Actions.VIEW)

            if self.session.can_manage_articles:
                allowed.append(Actions.EDIT)
                allowed.append(Actions.DELETE)

        if self.article.status == ArticleStatus.PRIVATE:
            if self.session.can_manage_articles:
                allowed.append(Actions.EDIT)
                allowed.append(Actions.VIEW)
                allowed.append(Actions.REQUEST_REVIEW)
                allowed.append(Actions.DELETE)

            if self.session.can_request_review:
                allowed.append(Actions.REQUEST_REVIEW)

        if self.article.status == ArticleStatus.REVIEW_REQUESTED:
            if self.session.can_manage_articles:
                allowed.append(Actions.EDIT)
                allowed.append(Actions.VIEW)
                allowed.append(Actions.DELETE)

            if self.session.can_review_articles:
                allowed.append(Actions.VIEW)
                allowed.append(Actions.REVIEW)

        if self.article.status == ArticleStatus.PENDING_APPROVAL:
            if self.session.can_manage_articles:
                allowed.append(Actions.VIEW)
                allowed.append(Actions.APPROVE)

        if self.article.status == ArticleStatus.RESTRICTED:
            if self.session.can_manage_articles:
                allowed.append(Actions.EDIT)
                allowed.append(Actions.VIEW)
                allowed.append(Actions.REQUEST_REVIEW) # Maybe to do a re-review?
                allowed.append(Actions.DELETE)

            if self.session.can_view_restricted:
                allowed.append(Actions.VIEW)

        return allowed
