import math

from flask import Blueprint, Request, request, render_template, url_for, flash, session

from project import models
from project.forms import CreateAccountForm, LoginForm, ArticleEditForm, ArticleReviewForm, ArticleApproveForm, RequestReviewForm

main = Blueprint("main", __name__)

PAGE_SIZE = 12

# Redirection
def redirect_access_denied():
    return render_template("access.html")

def redirect(default_url_for: str = "main.index", request: Request = None, only_redirect_if_next: bool = False):
    from flask import redirect as flask_redirect
    
    if request:
        next = request.args.get("next")

        if next:
            return flask_redirect(next)

    if not only_redirect_if_next:
        return flask_redirect(url_for(default_url_for))

# Landing page
@main.route("/")
def index():
    return articles()


# Login page
@main.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()

    if form.validate_on_submit():
        user = models.check_login(form.email.data, form.password.data)

        if user:
            session["user_id"] = user.id
            session["user_name"] = user.username
            session["can_review_articles"] = user.can_review_articles
            session["can_manage_articles"] = user.can_manage_articles
            session["can_manage_users"] = user.can_manage_users
            session["can_view_restricted"] = user.can_view_restricted
            session["can_request_review"] = user.can_request_review
            return redirect()

        flash("Invalid email address or password", "danger")

    return render_template("login.html", form=form)

@main.route("/create-account", methods=["GET", "POST"])
def create_account():
    if session.get("user_id"):
        return redirect()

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
                return redirect()

            except ValueError as error:
                flash(str(error), "danger")

            except Exception:
                models.mysql.connection.rollback()
                flash("Could not create your account. Please try again.", "danger")

    return render_template("create-account.html", form=form)


# Logout
@main.route("/logout", methods=["GET", "POST"])
def logout():
    session.clear()
    return redirect()


# Article
@main.route("/article/approve", methods=["GET", "POST"])
def article_approve():
    metadata = models.get_metadata()

    article = models.get_article(int(request.args["id"]))
    article.actions = models.get_actions(article, models.UserSession())

    if models.Action.APPROVE not in article.actions:
        return redirect_access_denied()

    review = models.get_article_review(article.id)
    article_request = models.get_article_review_request(article.id)

    if review is None:
        return redirect("main.index")

    form = ArticleApproveForm(obj=article) if request.method == "GET" else ArticleApproveForm()
    form.met.choices = [(m.id, m.value) for m in metadata]

    if request.method == "GET":
        form.outcome.data = "public" if review.is_public else "private"

    if form.validate_on_submit():
        article.metadata = [m for m in metadata if m.id in form.met.data]
        models.approve_article(article, models.UserSession().id, form.approval_notes.data, form.outcome.data == "public")
        return redirect(request=request)

    # Tags as they would be after the reviewer's changes
    proposed_metadata = [m.id for m in article.metadata if m.id not in review.removed_metadata] + review.added_metadata

    return render_template("article.html",
        form=form,
        mode="approve",
        article=article,
        review=review,
        article_request=article_request,
        metadata=metadata,
        selected_metadata=proposed_metadata,
        metadata_submit=False)

@main.route("/article/view", methods=["GET"])
def article_view():
    metadata = models.get_metadata()
    article = models.get_article(int(request.args["id"]))
    article.actions = models.get_actions(article, models.UserSession())

    if models.Action.VIEW not in article.actions:
        return redirect_access_denied()

    form = ArticleEditForm(obj=article) if request.method == "GET" else ArticleEditForm()
    form.met.choices = [(m.id, m.value) for m in metadata]

    return render_template("article.html", 
        form=form,
        mode="view",
        article=article,
        metadata=metadata,
        selected_metadata=[m.id for m in article.metadata],
        metadata_submit=False)

@main.route("/article/delete", methods=["GET", "POST"])
def article_delete():
    return "todo"

@main.route("/article/request", methods=["GET", "POST"])
def article_request_review():
    article = models.get_article(int(request.args["id"]))
    article.actions = models.get_actions(article, models.UserSession())

    if models.Action.REQUEST_REVIEW not in article.actions:
        return redirect_access_denied()

    form = RequestReviewForm()

    if form.validate_on_submit():
        user_session = models.UserSession()
        models.request_review(article.id, user_session.id, form.reason.data)
        return redirect(request=request)

    return render_template("request.html", form=form, article=article)


@main.route("/article/edit", methods=["GET", "POST"])
def article_edit():
    metadata = models.get_metadata()

    article = models.get_article(int(request.args["id"]))
    article.actions = models.get_actions(article, models.UserSession())

    if models.Action.EDIT not in article.actions:
        return redirect_access_denied()

    form = ArticleEditForm(obj=article) if request.method == "GET" else ArticleEditForm()
    form.met.choices = [(m.id, m.value) for m in metadata]

    if form.validate_on_submit():
        form.populate_obj(article)
        article.metadata = [m for m in metadata if m.id in form.met.data]
        models.update_article(article)
        return redirect(request=request)

    return render_template("article.html", 
        form=form,
        mode="edit",
        article=article,
        metadata=metadata,
        selected_metadata=[m.id for m in article.metadata],
        metadata_submit=False)
        
@main.route("/article/review", methods=["GET", "POST"])
def article_review():
    id = int(request.args["id"])
    metadata = models.get_metadata()

    article = models.get_article(id)
    article_request = models.get_article_review_request(id)
    article.actions = models.get_actions(article, models.UserSession())

    if models.Action.REVIEW not in article.actions:
        return redirect_access_denied()

    form = ArticleReviewForm(obj=article) if request.method == "GET" else ArticleReviewForm()
    form.met.choices = [(m.id, m.value) for m in metadata]

    if form.validate_on_submit():
        models.add_article_review(article, models.UserSession().id, form.review_notes.data, form.outcome.data == "public", form.met.data)
        return redirect(request=request)

    return render_template("article.html",
        form=form,
        mode="review",
        article=article,
        article_request=article_request,
        metadata=metadata,
        selected_metadata=[m.id for m in article.metadata],
        metadata_submit=False)

# Articles / Landing page
@main.route("/articles")
def articles():
    rd = redirect(request=request, only_redirect_if_next=True)
    if rd:
        return rd

    # Get parameters from request
    collectionIds = _none_if_empty(request.args.getlist("col", int))
    metadataIds = _none_if_empty(request.args.getlist("met", int))
    statuses = _none_if_empty(request.args.getlist("status", models.ArticleStatus))
    page = request.args.get("page", 1, int)
    selected_statuses = [s.value for s in statuses or []]

    # Create session wrapper
    user_session = models.UserSession()

    # Users not logged in should only see public articles
    if not user_session.active:
        statuses = [models.ArticleStatus.PUBLIC] # Not logged in, public only
    else:
        default_allowed = [s for s in models.ArticleStatus 
                           if user_session.can_view_restricted 
                           or s != models.ArticleStatus.RESTRICTED]

        if statuses is None:
            statuses = default_allowed

        statuses = [s for s in default_allowed if s in statuses] or default_allowed

    # Clamp page variables
    total = models.get_article_count(collectionIds, statuses, metadataIds)
    total_pages = max(1, math.ceil(total / PAGE_SIZE))
    page = min(max(page, 1), total_pages)

    # Get articles by filters and paging
    articles = models.get_all_articles(collectionIds, statuses, metadataIds, (page - 1) * PAGE_SIZE, PAGE_SIZE)

    # Create article actions
    for article in articles:
        article.actions = [a for a in models.get_actions(article, user_session)]

    # Render page
    return render_template("articles.html",
                           articles=articles,
                           collections=models.get_collections(),
                           metadata=models.get_metadata(),
                           statuses=list(models.ArticleStatus),
                           selected_collections=collectionIds or [],
                           selected_metadata=metadataIds or [],
                           selected_statuses=selected_statuses,
                           metadata_submit=True,
                           article_next=request.full_path,
                           page=page,
                           total_pages=total_pages)

def _none_if_empty(list):
    if len(list) == 0:
        return None

    return list