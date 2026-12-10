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
    can_delete_articles: bool # If true, User is able to delete articles
    can_approve_articles: bool # If true, User can approve articles

def get_user_by_email(email: str):
    with mysql.connection.cursor() as cur:
        cur.execute(
            "SELECT user.id, user.name, user.email, user.username, user.password_hash, can_review_articles, "
            "can_manage_articles, can_manage_users, can_view_restricted, can_request_review, can_delete_articles, can_approve_articles, "
            "user_group.name AS group_name FROM user JOIN user_group ON user_group.id = user.user_group_id WHERE email = %s",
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
            can_request_review=user["can_request_review"],
            can_delete_articles=user["can_delete_articles"],
            can_approve_articles=user["can_approve_articles"])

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

def create_user(name: str, username: str, email: str, password: str) -> int:
    password_hash = generate_password_hash(password)

    with mysql.connection.cursor() as cur:
        cur.execute("SELECT id FROM user_group WHERE `default` = 1")
        group = cur.fetchone()
        
        if not group:
            raise ValueError("No default user group was found.")
    
        cur.execute(
            "INSERT INTO `user` (user_group_id, `name`, email, username, password_hash) "
            "VALUES (%s, %s, %s, %s, %s)",
            (group["id"], name, email, username, password_hash),
        )

        user_id = cur.lastrowid

    mysql.connection.commit()
    return user_id


# Collections
def get_collections() -> list[tuple[int, str]]:
    with mysql.connection.cursor() as cur:
        cur.execute("SELECT id, name FROM collection")
        
        items: list[tuple[int, str]] = []
        for c in cur.fetchall():
            items.append((c["id"], c["name"]))

        return items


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

    def __init__(self, row: dict | None = None):
        if row is None:
            self.id = None
            self.collection_id = None
            self.collection_name = None
            self.added_date = None
            self.article_date = None
            self.title = ""
            self.description = ""
            self.public_notes = ""
            self.private_notes = ""
            self.file_url = ""
            self.status = ArticleStatus.PRIVATE
            self.metadata = []
        else:
            self.id = row["id"]
            self.collection_id = row["collection_id"]
            self.collection_name = row["collection_name"]
            self.added_date = row["added_date"]
            self.article_date = row["article_date"]
            self.title = row["title"]
            self.description = row["description"]
            self.public_notes = row["public_notes"]
            self.private_notes = row["private_notes"]
            self.file_url = row["file_attachment"]
            self.status = ArticleStatus(row["status"])

@dataclass
class ArticleReview:
    id: int
    article_id: int
    reviewed_by: int
    reviewer_name: str
    review_date: str
    review_notes: str
    is_public: bool
    added_metadata: list[int] # Metadata ids the reviewer wants added
    removed_metadata: list[int] # Metadata ids the reviewer wants removed

    def __init__(self, row: dict):
        self.id = row["id"]
        self.article_id = row["article_id"]
        self.reviewed_by = row["reviewed_by"]
        self.reviewer_name = row["reviewer_name"]
        self.review_date = row["review_date"]
        self.review_notes = row["review_notes"]
        self.is_public = bool(row["is_public"])
        self.added_metadata = []
        self.removed_metadata = []

@dataclass
class ArticleReviewRequest:
    id: int
    article_id: int
    reason: str
    request_date: str
    requested_by: int
    requested_by_name: str

    def __init__(self, row: dict):
        self.id = row["id"]
        self.article_id = row["article_id"]
        self.reason = row["reason"]
        self.request_date = row["request_date"]
        self.requested_by_name = row["requested_by_name"]
        self.requested_by = row["requested_by"]

# Article page
def _set_status(id: int, status: ArticleStatus):
    with mysql.connection.cursor() as cur:
            cur.execute(
                "UPDATE article SET status = %s WHERE article.id = %s",
                (status.value, id)
            )

def update_article(article: Article):
    with mysql.connection.cursor() as cur:
        cur.execute(
            "UPDATE article SET collection_id = %s, article_date = %s, title = %s, "
            "`description` = %s, public_notes = %s, private_notes = %s, file_attachment = %s "
            "WHERE article.id = %s",
            (article.collection_id, article.article_date, article.title,
             article.description, article.public_notes, article.private_notes,
             article.file_url, article.id)
        )

        # Replace the article metadata links with the current list
        cur.execute("DELETE FROM article_metadata WHERE article_id = %s", (article.id,))

        if article.metadata:
            cur.executemany(
                "INSERT INTO article_metadata (article_id, metadata_id) VALUES (%s, %s)",
                [(article.id, item.id) for item in article.metadata]
            )

    mysql.connection.commit()

def add_article(article: Article):
    with mysql.connection.cursor() as cur:
        cur.execute(
            "INSERT INTO article (collection_id, article_date, title, "
            "`description`, public_notes, private_notes, file_attachment, status) VALUES "
            "(%s, %s, %s, %s, %s, %s, %s, %s)",
            (article.collection_id, article.article_date, article.title,
             article.description, article.public_notes, article.private_notes,
             article.file_url, article.status.value)
        )

        cur.execute("SELECT LAST_INSERT_ID() as id")
        new_id = cur.fetchone()["id"]
        article.id = new_id

        if article.metadata:
            cur.executemany(
                "INSERT INTO article_metadata (article_id, metadata_id) VALUES (%s, %s)",
                [(article.id, item.id) for item in article.metadata]
            )

    mysql.connection.commit()

    return article

def delete_article(article: Article):
    with mysql.connection.cursor() as cur:
        cur.execute(
            "DELETE FROM article WHERE article.id = %s",
            (article.id,)
        )

    mysql.connection.commit()

# Review
def request_review(articleId: int, userId: int, reason: str):
    with mysql.connection.cursor() as cur:
        cur.execute(
            "REPLACE INTO article_review_request (article_id, requested_by, reason) "
            "VALUES (%s, %s, %s)",
            (articleId, userId, reason)
        )

        _set_status(articleId, ArticleStatus.REVIEW_REQUESTED)

    mysql.connection.commit()

def add_article_review(article: Article, user_id: int, review_notes: str, is_public: bool, metadata_ids: list[int]):
    # Store the reviewer tags as changes against the article current tags
    current_ids = [m.id for m in article.metadata]
    changes = ([(id, "add") for id in metadata_ids if id not in current_ids] +
               [(id, "delete") for id in current_ids if id not in metadata_ids])

    with mysql.connection.cursor() as cur:
        # REPLACE removes any earlier review of this article (and its metadata changes)
        cur.execute(
            "REPLACE INTO article_review (article_id, reviewed_by, review_notes, is_public) "
            "VALUES (%s, %s, %s, %s)",
            (article.id, user_id, review_notes, is_public)
        )

        review_id = cur.lastrowid

        if changes:
            cur.executemany(
                "INSERT INTO article_review_metadata (article_review_id, metadata_id, `action`) "
                "VALUES (%s, %s, %s)",
                [(review_id, id, action) for id, action in changes]
            )

    _set_status(article.id, ArticleStatus.PENDING_APPROVAL)
    mysql.connection.commit()

def get_article_review(article_id: int):
    with mysql.connection.cursor() as cur:
        cur.execute(
            "SELECT article_review.*, user.name AS reviewer_name "
            "FROM article_review JOIN user ON user.id = article_review.reviewed_by "
            "WHERE article_review.article_id = %s",
            (article_id,)
        )

        row = cur.fetchone()

        if row is None:
            return None

        review = ArticleReview(row)

        cur.execute(
            "SELECT metadata_id, `action` FROM article_review_metadata WHERE article_review_id = %s",
            (review.id,)
        )

        for row in cur:
            if row["action"] == "add":
                review.added_metadata.append(row["metadata_id"])
            else:
                review.removed_metadata.append(row["metadata_id"])

        return review

# Approval
def approve_article(article: Article, user_id: int, approval_notes: str, is_public: bool):
    # Saves the approved tags
    update_article(article)

    with mysql.connection.cursor() as cur:
        cur.execute(
            "REPLACE INTO article_approval (article_id, approved_by, approval_notes, is_public) "
            "VALUES (%s, %s, %s, %s)",
            (article.id, user_id, approval_notes, is_public)
        )

    _set_status(article.id, ArticleStatus.PUBLIC if is_public else ArticleStatus.RESTRICTED)
    mysql.connection.commit()

def get_article(id: int):
   with mysql.connection.cursor() as cur:
        cur.execute(
            "SELECT article.*, collection.name AS collection_name "
            "FROM article JOIN collection ON collection.id = article.collection_id "
            "WHERE article.id = %s",
            (id,)
        )

        row = cur.fetchone()

        if row is None:
            return None

        article = Article(row)
        article.metadata = get_article_metadata(article.id)

        return article

def get_article_review_request(id: int):
   with mysql.connection.cursor() as cur:
        cur.execute(
            "SELECT article_review_request.*, user.name AS requested_by_name "
            "FROM article_review_request JOIN user ON user.id = article_review_request.requested_by "
            "WHERE article_review_request.article_id = %s",
            (id,)
        )

        row = cur.fetchone()

        if row is None:
            return None

        return ArticleReviewRequest(row)
   

# Home page (filtering)
def _add_params(lst):
    return ", ".join(["%s"] * len(lst))

def _build_filter(search: str | None,
                  collectionIds: list[int] | None,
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

    if search is not None and len(search) > 0:
        query += f"(article.title LIKE %s OR article.description LIKE %s OR article.public_notes LIKE %s) AND "
        params += [search, search, search]

    if len(query) == 0:
        return "", []

    return f" WHERE {query[:-5]}", params

def get_all_articles(search: str | None,
                 collectionIds: list[int] | None,
                 statuses: list[ArticleStatus] | None,
                 metadataIds: list[int] | None,
                 offset: int = 0,
                 count: int = 100):

    where, params = _build_filter(search, collectionIds, statuses, metadataIds)

    selectArticles = ("SELECT article.*, collection.name AS collection_name "
    "FROM article JOIN collection ON collection.id = article.collection_id")

    # Execute
    with mysql.connection.cursor() as articleCursor:
        # Articles
        articleCursor.execute(f"{selectArticles}{where} ORDER BY added_date DESC LIMIT %s OFFSET %s",
                    params + [count, offset])

        page: list[Article] = []
        
        for row in articleCursor:
            article = Article(row)
            article.metadata = get_article_metadata(article.id)
            page.append(article)

        return page

def get_article_count(search: str | None, 
                      collectionIds: list[int] | None,
                      statuses: list[ArticleStatus] | None,
                      metadataIds: list[int] | None) -> int:
    where, params = _build_filter(search, collectionIds, statuses, metadataIds)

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


# Actions
class UserSession:
    id: int | None
    username: str | None
    can_review_articles: bool
    can_manage_articles: bool
    can_manage_users: bool
    can_view_restricted: bool
    can_request_review: bool
    can_delete_articles: bool
    can_approve_articles: bool

    def __init__(self):
        self.id = session.get("user_id")
        self.username = session.get("user_name")
        self.can_review_articles = bool(session.get("can_review_articles"))
        self.can_manage_articles = bool(session.get("can_manage_articles"))
        self.can_manage_users = bool(session.get("can_manage_users"))
        self.can_view_restricted = bool(session.get("can_view_restricted"))
        self.can_request_review = bool(session.get("can_request_review"))
        self.can_delete_articles = bool(session.get("can_delete_articles"))
        self.can_approve_articles = bool(session.get("can_approve_articles"))

    @property
    def active(self):
        return self.id is not None

class Action(Enum):
    VIEW = "view" # The article can be viewed by the user
    EDIT = "edit" # This article can be edited by the user
    DELETE = "delete" # The article can be deleted by the user
    REQUEST_REVIEW = "request_review" # The user can request for a review
    REVIEW = "review" # The article can be reviewed by the user
    APPROVE = "approve" # The article can be approved by the user
    
    @property
    def label(self):
        return self.value.replace("_", " ").capitalize()

# Gets the available actions that can be performed on an article based on the article's
# status and user's policies
def get_actions(article: Article, session: UserSession) -> list[Action]:
    allowed: set[Action] = set()

    # Logged out user
    if not session.active:
        if article.status == ArticleStatus.PUBLIC:
            return [Action.VIEW]

    # Logged in user
    if article.status == ArticleStatus.PUBLIC:
        allowed.add(Action.VIEW)

        if session.can_manage_articles:
            allowed.add(Action.EDIT)

        if session.can_delete_articles:
            allowed.add(Action.DELETE)

    if article.status == ArticleStatus.PRIVATE:
        if session.can_manage_articles:
            allowed.add(Action.EDIT)
            allowed.add(Action.VIEW)
            allowed.add(Action.REQUEST_REVIEW)

        if session.can_delete_articles:
            allowed.add(Action.DELETE)

        if session.can_request_review:
            allowed.add(Action.REQUEST_REVIEW)

    if article.status == ArticleStatus.REVIEW_REQUESTED:
        if session.can_manage_articles:
            allowed.add(Action.EDIT)
            allowed.add(Action.VIEW)

        if session.can_delete_articles:
            allowed.add(Action.DELETE)

        if session.can_review_articles:
            allowed.add(Action.VIEW)
            allowed.add(Action.REVIEW)

    if article.status == ArticleStatus.PENDING_APPROVAL:
        if session.can_manage_articles:
            allowed.add(Action.VIEW)

        if session.can_approve_articles:
            allowed.add(Action.APPROVE)

    if article.status == ArticleStatus.RESTRICTED:
        if session.can_view_restricted:
            allowed.add(Action.VIEW)
        
        if session.can_view_restricted and session.can_manage_articles:
            allowed.add(Action.EDIT)
            allowed.add(Action.VIEW)
            allowed.add(Action.REQUEST_REVIEW) # Maybe to do a re-review?

        if session.can_delete_articles:
            allowed.add(Action.DELETE)

    return [a for a in Action if a in allowed] # Return an ordered list