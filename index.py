from flask import Flask
from flask import url_for
from flask import redirect
from flask import render_template
from flask import request

from DataStore.MySQL import MySQL
dns = {
    'user': 'admin',
    'host': 'sato-database-1.ccxbpxtjr0pp.ap-northeast-1.rds.amazonaws.com',
    'password': 'kchgken17',
    'database': 'kaggle'
}
db = MySQL(**dns)

app = Flask(__name__)

@app.route('/')
def main():
    props = {'title': 'Users List', 'msg': 'Users List'}
    stmt = 'SELECT * FROM users'
    users = db.query(stmt)
    html = render_template('users.html', props=props, users=users)
    return html

@app.route('/overview')
def overview():
    return render_template('overview.html')

@app.route('/users/<int:id>')
def user(id):
    props = {'title': 'User Information', 'msg': 'User Information'}
    stmt = 'SELECT * FROM users WHERE id = ?'
    user = db.query(stmt, id, prepared=True)
    html = render_template('user.html', props=props,user=user[0])
    return html

@app.route('/users/new', methods=['GET', 'POST'])
def new_user():
    if request.method == 'POST':
        user_id = request.form.get('id')  # IDは任意（自動採番なら不要）
        name = request.form['name']

        # SQL文の準備（IDを手動で入力する場合）
        if user_id and user_id.strip():
            stmt = 'INSERT INTO users (id, name) VALUES (?, ?)'
            db.query(stmt, (user_id, name), prepared=True)
        else:
            stmt = 'INSERT INTO users (name) VALUES (?)'
            db.query(stmt, (name,), prepared=True)

        # 登録後は一覧ページへリダイレクト
        return redirect(url_for('main'))

    props = {'title': 'New User', 'msg': '新規ユーザ登録'}
    return render_template('user_form.html', props=props)

@app.route('/users/<int:user_id>/delete', methods=['POST'])
def delete_user(user_id):
    try:
        stmt = 'DELETE FROM users WHERE id = ?'
        db.query(stmt, user_id, prepared=True)
    except Exception as e:
        print(f'削除エラー: {str(e)}')

    return redirect(url_for('main'))

@app.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
def edit_user(user_id):
    if request.method == 'POST':
        # フォームから値を取得
        new_name = request.form['name']
        age = request.form.get('age')
        gender = request.form.get('gender')

        try:
            # 年齢と性別を含めて更新
            stmt = 'UPDATE users SET name = ?, age = ?, gender = ? WHERE id = ?'
            db.query(stmt, (new_name, age if age else None, gender if gender else None, user_id), prepared=True)
            return redirect(url_for('main'))
        except Exception as e:
            print(f'更新エラー: {str(e)}')
            return redirect(url_for('main'))

    # GETリクエスト：編集フォームを表示
    props = {'title': 'Edit User', 'msg': 'ユーザー情報編集'}
    stmt = 'SELECT * FROM users WHERE id = ?'
    user = db.query(stmt, user_id, prepared=True)

    if user:
        return render_template('user_edit.html', props=props, user=user[0])
    else:
        return redirect(url_for('main'))

@app.route('/setup')
def setup():
    try:
        db.query('ALTER TABLE users ADD COLUMN age INT')
        db.query('ALTER TABLE users ADD COLUMN gender VARCHAR(10)')
        return "カラムの追加が完了しました"
    except Exception as e:
        return f"エラー: {str(e)}"

@app.route('/services')
def services():
    return render_template('services.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/users/update')
def user_update_list():
    props = {'title': 'ユーザー情報更新', 'msg': 'ユーザー情報更新'}
    stmt = 'SELECT * FROM users'
    users = db.query(stmt)
    return render_template('user_update_list.html', props=props, users=users)

@app.errorhandler(404)
def not_found(error):
    return redirect(url_for('main'))

if __name__ == '__main__':
    app.run(debug=True)