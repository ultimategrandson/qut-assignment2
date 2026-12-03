from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, DateField, FileField, DateTimeField, SelectMultipleField, SelectField
from wtforms.validators import DataRequired, Email

class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Login")

class ArticleEditForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired()])
    collection = SelectField("Collection", validators=[DataRequired(), ])
    description = StringField("Description", validators=[])
    public_notes = StringField("Public Notes", validators=[])
    private_notes = StringField("Private Notes", validators=[])
    file_attachment = FileField("File Attachment", validators=[DataRequired()])
    article_date = DateField("Article Date", validators=[DataRequired()])
    added_date = DateTimeField("Added Date", validators=[DataRequired()])
    met = SelectMultipleField("Tags", coerce=int)
    submit = SubmitField("Save")