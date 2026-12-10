from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, DateField, FileField, DateTimeField, SelectMultipleField, SelectField
from wtforms.validators import DataRequired, Email, EqualTo, Length

class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Login")

class DeleteForm(FlaskForm):
    submit = SubmitField("Delete")

class RequestReviewForm(FlaskForm):
    reason = StringField("Reason", validators=[DataRequired()])

class ArticleEditForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired()])
    collection_id = SelectField("Collection", validators=[DataRequired()], coerce=int)
    description = StringField("Description", validators=[])
    public_notes = StringField("Public Notes", validators=[])
    private_notes = StringField("Private Notes", validators=[])
    #file_attachment = FileField("File Attachment", validators=[DataRequired()])
    article_date = DateField("Article Date", validators=[DataRequired()])
    #added_date = DateTimeField("Added Date", validators=[DataRequired()])
    met = SelectMultipleField("Tags", coerce=int)
    submit = SubmitField("Save")

class ArticleReviewForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired()])
    #collection = SelectField("Collection", validators=[DataRequired()])
    description = StringField("Description", validators=[])
    public_notes = StringField("Public Notes", validators=[])
    private_notes = StringField("Private Notes", validators=[])
    #file_attachment = FileField("File Attachment", validators=[DataRequired()])
    article_date = DateField("Article Date", validators=[DataRequired()])
    #added_date = DateTimeField("Added Date", validators=[DataRequired()])
    met = SelectMultipleField("Tags", coerce=int)
    review_notes = StringField("Review Notes")
    outcome = SelectField("Outcome", choices=[("public", "Public"), ("private", "Private")], default="public")
    submit = SubmitField("Save")

class ArticleApproveForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired()])
    #collection = SelectField("Collection", validators=[DataRequired()])
    description = StringField("Description", validators=[])
    public_notes = StringField("Public Notes", validators=[])
    private_notes = StringField("Private Notes", validators=[])
    #file_attachment = FileField("File Attachment", validators=[DataRequired()])
    article_date = DateField("Article Date", validators=[DataRequired()])
    #added_date = DateTimeField("Added Date", validators=[DataRequired()])
    met = SelectMultipleField("Tags", coerce=int)
    approval_notes = StringField("Approval Notes")
    outcome = SelectField("Outcome", choices=[("public", "Public"), ("private", "Private")], default="public")
    submit = SubmitField("Approve")

class CreateAccountForm(FlaskForm):
    name = StringField("Full Name", validators=[DataRequired(), Length(min=2, max=200)])
    username = StringField("Username", validators=[DataRequired(), Length(min=2, max=50)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=200)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=8)])
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")]
    )
    submit = SubmitField("Create Account")