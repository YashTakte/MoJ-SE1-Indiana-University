# moj/forms.py
import re

from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, SelectField
from wtforms.validators import DataRequired, ValidationError, Email, EqualTo
from wtforms import TextAreaField
from wtforms.validators import Length
from wtforms.fields import DateField  # A14 EC1: for PruneHistoryForm
from moj.models import User


class LoginForm(FlaskForm):
    """Form for user login."""
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')


class RegistrationForm(FlaskForm):
    """Form for new user registration."""
    username = StringField('Username', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    password2 = PasswordField(
        'Repeat Password', validators=[DataRequired(), EqualTo('password')]
    )
    submit = SubmitField('Register')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user is not None:
            raise ValidationError('Please use a different username.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user is not None:
            raise ValidationError('Please use a different email address.')


class ChangePasswordForm(FlaskForm):
    """Form for changing password (A10)."""
    old_password = PasswordField('Current Password', validators=[DataRequired()])
    new_password = PasswordField('New Password', validators=[DataRequired()])
    new_password2 = PasswordField(
        'Repeat New Password',
        validators=[DataRequired(), EqualTo('new_password')]
    )
    submit = SubmitField('Update Password')

    # Extra credit (+2): complexity validator
    def validate_new_password(self, new_password):
        pwd = new_password.data or ""
        if len(pwd) < 15:
            raise ValidationError('Password must be at least 15 characters long.')
        if not re.search(r'[0-9]', pwd):
            raise ValidationError('Password must include at least one digit.')
        if not re.search(r'[A-Z]', pwd):
            raise ValidationError('Password must include at least one uppercase letter.')
        if not re.search(r'[a-z]', pwd):
            raise ValidationError('Password must include at least one lowercase letter.')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>_\-\[\]\\;/+=~`\'|]', pwd):
            raise ValidationError('Password must include at least one symbol.')


class JokeForm(FlaskForm):
    """Form for submitting a new joke."""
    body = TextAreaField('Joke Body', validators=[
        DataRequired(), Length(min=1, max=280)])
    submit = SubmitField('Submit Joke')


class AdminJokeForm(JokeForm):
    """Admin edit form extends JokeForm with a justification field."""
    justification = TextAreaField(
        'Admin Justification',
        validators=[DataRequired(), Length(min=5, max=256)]
    )


class AdminUserForm(FlaskForm):
    """Form for admins to modify a user's role with justification."""
    role = SelectField(
        'Role',
        choices=[('user', 'user'), ('admin', 'admin')],
        validators=[DataRequired()],
    )
    justification = TextAreaField(
        'Admin Justification',
        validators=[DataRequired(), Length(min=5, max=256)],
    )
    submit = SubmitField('Save')


class RatingForm(FlaskForm):
    """Select 1–5 stars."""
    score = SelectField(
        'Rating (1–5)',
        choices=[(1, '1 Star'), (2, '2 Stars'), (3, '3 Stars'),
                 (4, '4 Stars'), (5, '5 Stars')],
        coerce=int
    )
    submit = SubmitField('Submit Rating')


class PruneHistoryForm(FlaskForm):
    """Form for admins to prune old UserAction logs."""
    date = DateField('Delete logs before', validators=[DataRequired()])
    justification = TextAreaField(
        'Justification',
        validators=[DataRequired(), Length(min=5, max=256)],
    )
    submit = SubmitField('Prune History')
