# /admin/edit_joke/<id> : admin-only edit using AdminJokeForm
@app.route('/admin/edit_joke/<int:joke_id>', methods=['GET', 'POST'])
@login_required
def admin_edit_joke(joke_id):
    if current_user.role != 'admin':
        abort(403)

    joke = Joke.query.get_or_404(joke_id)
    form = AdminJokeForm()

    if form.validate_on_submit():
        joke.body = form.body.data
        db.session.commit()
        # future: record form.justification.data in audit log
        flash('Admin edit successful.')
        return redirect(url_for('admin_panel'))
    elif request.method == 'GET':
        form.body.data = joke.body

    return render_template('admin_edit_joke.html', title='Admin Edit Joke', form=form, joke=joke)

# /admin_panel : admin-only dashboard
@app.route('/admin_panel')
@login_required
def admin_panel():
    if current_user.role != 'admin':
        abort(403)

    users = User.query.order_by(User.username).all()
    jokes = Joke.query.order_by(Joke.timestamp.desc()).all()

    return render_template('admin_panel.html', title="Admin Panel", users=users, jokes=jokes)
