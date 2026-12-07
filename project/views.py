import math
import os
from functools import wraps
from flask import (Blueprint, request, render_template, redirect, url_for,
                   flash, session, abort, current_app)
from werkzeug.utils import secure_filename

from project import models
from project.forms import LoginForm, CreateAccountForm

main = Blueprint("main", __name__)
PAGE_SIZE = 10
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "pdf", "mp4", "mp3", "doc", "docx"}


def permission_required(flag):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not session.get("user_id"):
                return redirect(url_for("main.login", next=request.path))
            if not session.get(flag):
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator


def _metadata_ids():
    return [int(value) for value in request.args.getlist("met") if value.isdigit()]


def _collection_ids():
    return [int(value) for value in request.args.getlist("col") if value.isdigit()]


def _statuses():
    valid = {status.value: status for status in models.ArticleStatus}
    return [valid[value] for value in request.args.getlist("status") if value in valid]


def _save_attachment(upload):
    if not upload or not upload.filename:
        return None
    filename = secure_filename(upload.filename)
    if not filename or "." not in filename or filename.rsplit(".", 1)[1].lower() not in ALLOWED_EXTENSIONS:
        raise ValueError("Please upload a supported image, document, audio or video file.")
    folder = os.path.join(current_app.static_folder, "img")
    os.makedirs(folder, exist_ok=True)
    # Avoid overwriting an existing attachment.
    base, ext = os.path.splitext(filename)
    candidate = filename
    number = 1
    while os.path.exists(os.path.join(folder, candidate)):
        candidate = f"{base}_{number}{ext}"
        number += 1
    upload.save(os.path.join(folder, candidate))
    return candidate


def _article_form_values(article=None):
    collection_id = request.form.get("collection", type=int)
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    public_notes = request.form.get("public_notes", "").strip()
    private_notes = request.form.get("private_notes", "").strip()
    article_date = request.form.get("article_date") or None
    metadata_ids = [int(value) for value in request.form.getlist("met") if value.isdigit()]
    if not title or len(title) > 200:
        raise ValueError("A title is required and must be no more than 200 characters.")
    if not collection_id or not any(int(c["id"]) == collection_id for c in models.get_collections()):
        raise ValueError("Please select a valid collection.")
    attachment = _save_attachment(request.files.get("file_attachment"))
    if not attachment:
        attachment = article.file_url if article else "temp"
    valid_metadata = {item.id for item in models.get_metadata()}
    if any(item not in valid_metadata for item in metadata_ids):
        raise ValueError("Please select valid metadata values.")
    return (collection_id, title, description, public_notes, private_notes,
            attachment, article_date, metadata_ids)


@main.route("/")
def index():
    return redirect(url_for("main.articles"))


@main.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = models.check_login(form.email.data.strip(), form.password.data)
        if user:
            session.clear()
            session["user_id"] = user.id
            session["user_name"] = user.username
            session["can_review_articles"] = bool(user.can_review_articles)
            session["can_manage_articles"] = bool(user.can_manage_articles)
            session["can_manage_users"] = bool(user.can_manage_users)
            session["can_view_restricted"] = bool(user.can_view_restricted)
            session["can_request_review"] = bool(user.can_request_review)
            next_url = request.args.get("next", "")
            if next_url.startswith("/") and not next_url.startswith("//"):
                return redirect(next_url)
            return redirect(url_for("main.index"))
        flash("Invalid email address or password.", "danger")
    return render_template("login.html", form=form)

@main.route("/create-account", methods=["GET", "POST"])
def create_account():
    if session.get("user_id"):
        return redirect(url_for("main.index"))
    form = CreateAccountForm()
    if form.validate_on_submit():
        name = form.name.data.strip()
        username = form.username.data.strip()
        email = form.email.data.strip().lower()
        if models.email_or_username_exists(email, username):
            flash("An account with that email or username already exists.", "danger")
        else:
            try:
                models.create_user(name, username, email, form.password.data)
                flash("Your account has been created. Please sign in.", "success")
                return redirect(url_for("main.login"))
            except ValueError as error:
                flash(str(error), "danger")
            except Exception:
                models.mysql.connection.rollback()
                current_app.logger.exception("Unable to create user account")
                flash("Could not create your account. Please try again.", "danger")
    return render_template("create-account.html", form=form)

@main.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been signed out.", "success")
    return redirect(url_for("main.index"))


@main.route("/articles")
def articles():
    collection_ids = _collection_ids() or None
    metadata_ids = _metadata_ids() or None
    requested_statuses = _statuses()
    search_term = request.args.get("q", "").strip()[:100]
    page = max(1, request.args.get("page", 1, type=int) or 1)

    if not session.get("user_id"):
        statuses = [models.ArticleStatus.PUBLIC]
        metadata_ids = metadata_ids
    elif session.get("can_manage_articles"):
        statuses = requested_statuses or None
    elif session.get("can_review_articles"):
        reviewer_allowed = [models.ArticleStatus.PUBLIC, models.ArticleStatus.REVIEW_REQUESTED]
        statuses = [status for status in requested_statuses if status in reviewer_allowed] or reviewer_allowed
    else:
        statuses = [models.ArticleStatus.PUBLIC]

    if not session.get("can_view_restricted"):
        if statuses is None:
            statuses = [s for s in models.ArticleStatus if s != models.ArticleStatus.RESTRICTED]
        else:
            statuses = [s for s in statuses if s != models.ArticleStatus.RESTRICTED]

    # Reviewer visibility is limited to records matching their profile metadata.
    if session.get("can_review_articles") and not session.get("can_manage_articles"):
        with models.mysql.connection.cursor() as cur:
            cur.execute("SELECT metadata_id FROM user_metadata WHERE user_id=%s", (session["user_id"],))
            reviewer_metadata = [row["metadata_id"] for row in cur.fetchall()]
        if reviewer_metadata:
            metadata_ids = list(set((metadata_ids or []) + reviewer_metadata))
        else:
            statuses = [models.ArticleStatus.PUBLIC]

    total = models.get_article_count(collection_ids, statuses, metadata_ids, search_term)
    total_pages = max(1, math.ceil(total / PAGE_SIZE))
    page = min(page, total_pages)
    found_articles = models.search_articles(
        collection_ids, statuses, metadata_ids, search_term,
        (page - 1) * PAGE_SIZE, PAGE_SIZE
    )
    return render_template(
        "articles.html", articles=found_articles,
        collections=models.get_collections(), metadata=models.get_metadata(),
        statuses=list(models.ArticleStatus),
        selected_collections=collection_ids or [],
        selected_metadata=metadata_ids or [],
        selected_statuses=[s.value for s in requested_statuses],
        metadata_submit=True, page=page, total_pages=total_pages,
        search_term=search_term
    )


@main.route("/articles/<int:article_id>", methods=["GET"])
def article_details(article_id):
    article = models.get_article(article_id)
    if not article:
        abort(404)
    allowed = article.status == models.ArticleStatus.PUBLIC
    if session.get("can_manage_articles") or session.get("can_view_restricted"):
        allowed = True
    if session.get("can_review_articles") and article.status in (
        models.ArticleStatus.REVIEW_REQUESTED, models.ArticleStatus.PUBLIC
    ):
        allowed = True
        if article.status == models.ArticleStatus.REVIEW_REQUESTED and not session.get("can_manage_articles"):
            with models.mysql.connection.cursor() as cur:
                cur.execute("SELECT metadata_id FROM user_metadata WHERE user_id=%s", (session["user_id"],))
                reviewer_metadata = {row["metadata_id"] for row in cur.fetchall()}
            if not reviewer_metadata.intersection({item.id for item in article.metadata}):
                allowed = False
    if not allowed:
        abort(403)
    review = models.get_article_review(article_id)
    approval = models.get_article_approval(article_id)
    return render_template("item-details.html", article=article, review=review, approval=approval)


@main.route("/articles/add", methods=["GET", "POST"])
@permission_required("can_manage_articles")
def add_article():
    if request.method == "POST":
        try:
            values = _article_form_values()
            article_id = models.create_article(*values)
            flash("Collection item added and submitted for community review.", "success")
            return redirect(url_for("main.article_details", article_id=article_id))
        except ValueError as error:
            flash(str(error), "danger")
        except Exception:
            models.mysql.connection.rollback()
            current_app.logger.exception("Unable to add collection item")
            flash("The item could not be saved. Check the form and database connection.", "danger")
    return render_template("article-form.html", article=None,
                           collections=models.get_collections(), metadata=models.get_metadata())


@main.route("/articles/<int:article_id>/edit", methods=["GET", "POST"])
@permission_required("can_manage_articles")
def edit_article(article_id):
    article = models.get_article(article_id)
    if not article:
        abort(404)
    if request.method == "POST":
        try:
            values = _article_form_values(article)
            models.update_article(article_id, *values)
            flash("Collection item updated.", "success")
            return redirect(url_for("main.article_details", article_id=article_id))
        except ValueError as error:
            flash(str(error), "danger")
        except Exception:
            models.mysql.connection.rollback()
            current_app.logger.exception("Unable to update collection item")
            flash("The item could not be updated.", "danger")
    return render_template("article-form.html", article=article,
                           collections=models.get_collections(), metadata=models.get_metadata())


@main.route("/articles/<int:article_id>/delete", methods=["POST"])
@permission_required("can_manage_articles")
def delete_article(article_id):
    if not models.get_article(article_id):
        abort(404)
    try:
        models.delete_article(article_id)
        flash("Collection item deleted.", "success")
    except Exception:
        models.mysql.connection.rollback()
        current_app.logger.exception("Unable to delete collection item")
        flash("The item could not be deleted.", "danger")
    return redirect(url_for("main.articles"))


@main.route("/articles/<int:article_id>/assess", methods=["GET", "POST"])
@permission_required("can_review_articles")
def assess_article(article_id):
    article = models.get_article(article_id)
    if not article:
        abort(404)
    if article.status not in (models.ArticleStatus.REVIEW_REQUESTED,):
        abort(403)
    with models.mysql.connection.cursor() as cur:
        cur.execute("SELECT metadata_id FROM user_metadata WHERE user_id=%s", (session["user_id"],))
        reviewer_ids = {row["metadata_id"] for row in cur.fetchall()}
    article_ids = {item.id for item in article.metadata}
    if not reviewer_ids.intersection(article_ids):
        abort(403)
    review = models.get_article_review(article_id)
    if request.method == "POST":
        notes = request.form.get("review_notes", "").strip()
        outcome = request.form.get("review_outcome")
        if not notes or outcome not in ("public", "private"):
            flash("Review notes and a valid access recommendation are required.", "danger")
        else:
            try:
                selected = [int(value) for value in request.form.getlist("met") if value.isdigit()]
                valid = {item.id for item in models.get_metadata()}
                if not set(selected).issubset(valid):
                    raise ValueError("Invalid metadata selection.")
                models.submit_article_review(
                    article_id, session["user_id"], notes, outcome == "public", selected
                )
                flash("Your review has been submitted for final approval.", "success")
                return redirect(url_for("main.article_details", article_id=article_id))
            except Exception:
                models.mysql.connection.rollback()
                current_app.logger.exception("Unable to submit article review")
                flash("The review could not be submitted.", "danger")
    return render_template("item-assess.html", article=article,
                           metadata=models.get_metadata(),
                           selected_metadata=[item.id for item in article.metadata],
                           review=review, approval=None, stage="review")


@main.route("/articles/<int:article_id>/approve", methods=["GET", "POST"])
@permission_required("can_manage_articles")
def approve_article(article_id):
    article = models.get_article(article_id)
    if not article:
        abort(404)
    if article.status != models.ArticleStatus.PENDING_APPROVAL:
        abort(403)
    review = models.get_article_review(article_id)
    if not review:
        abort(403)
    if request.method == "POST":
        notes = request.form.get("approval_notes", "").strip()
        outcome = request.form.get("final_outcome")
        if outcome not in ("public", "private"):
            flash("Please select a valid final access outcome.", "danger")
            outcome = None
        try:
            if outcome is None:
                raise ValueError("A valid final access outcome is required.")
            values = _article_form_values(article)
            models.submit_article_approval(
                article_id, session["user_id"], notes, outcome == "public",
                *values
            )
            flash("Final access decision recorded.", "success")
            return redirect(url_for("main.article_details", article_id=article_id))
        except ValueError as error:
            flash(str(error), "danger")
        except Exception:
            models.mysql.connection.rollback()
            current_app.logger.exception("Unable to approve collection item")
            flash("The final decision could not be saved.", "danger")
    return render_template("item-assess.html", article=article,
                           metadata=models.get_metadata(),
                           selected_metadata=models.get_reviewed_metadata_ids(article_id),
                           review=review, approval=None, stage="approval", collections=models.get_collections())


# Retain the original browser-only previews for layout checks.
@main.route("/preview")
def preview_home():
    return redirect(url_for("main.articles"))