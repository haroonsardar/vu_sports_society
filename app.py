from flask import Flask, render_template, redirect, url_for, flash, request
from models import db, User, Sport, Team, Event, Message
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, login_user, logout_user, login_required, current_user

app = Flask(__name__)
app.config['SECRET_KEY'] = 'vu_sports_super_secret_key_123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

with app.app_context():
    db.create_all()

@app.route('/')
def home():
    return render_template('index.html')

# ================= AUTHENTICATION =================
@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated: return redirect(url_for('home'))
    if request.method == 'POST':
        name, email, password, role = request.form.get('name'), request.form.get('email'), request.form.get('password'), request.form.get('role')
        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')
        status = 'Approved' if role == 'Admin' else 'Pending'
        user = User(name=name, email=email, password=hashed_pw, role=role, approval_status=status)
        db.session.add(user)
        db.session.commit()
        flash(f'Account created! Wait for approval.', 'success')
        return redirect(url_for('login'))
    return render_template('auth/register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated: return redirect(url_for('home'))
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form.get('email')).first()
        if user and bcrypt.check_password_hash(user.password, request.form.get('password')):
            if getattr(user, 'is_blocked', False):
                flash('Your account has been blocked by Admin.', 'danger')
                return redirect(url_for('login'))
            if user.approval_status != 'Approved':
                flash('Account Pending. Wait for approval.', 'danger')
                return redirect(url_for('login'))
            login_user(user)
            return redirect(url_for(f"{user.role.lower()}_dashboard"))
        flash('Login Unsuccessful.', 'danger')
    return render_template('auth/login.html')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('home'))

# ================= SHARED ROUTES =================
@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        current_user.name = request.form.get('name')
        if current_user.role == 'Participant':
            current_user.past_achievements = request.form.get('achievements')
        else:
            current_user.expertise = request.form.get('expertise')
            current_user.availability = request.form.get('availability')
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('profile'))
    return render_template('shared/profile.html')

@app.route('/communication', methods=['GET', 'POST'])
@login_required
def communication():
    if request.method == 'POST':
        msg = Message(sender_id=current_user.id, content=request.form.get('content'))
        db.session.add(msg)
        db.session.commit()
        return redirect(url_for('communication'))
    messages = Message.query.order_by(Message.timestamp.desc()).all()
    return render_template('shared/communication.html', messages=messages)

@app.route('/events')
@login_required
def view_events():
    events = Event.query.all()
    return render_template('shared/events.html', events=events)

@app.route('/leaderboard')
@login_required
def leaderboard():
    teams = Team.query.order_by(Team.wins.desc()).all()
    return render_template('shared/leaderboard.html', teams=teams)

# ================= ADMIN DASHBOARD & CONTROLS =================
@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'Admin': return redirect(url_for('home'))
    pending = User.query.filter_by(approval_status='Pending').all()
    all_users = User.query.filter(User.role != 'Admin').all()
    sports = Sport.query.all()
    coaches = User.query.filter_by(role='Coach', approval_status='Approved').all()
    
    # Reports / Stats
    stats = {
        'total_users': User.query.count(),
        'total_participants': User.query.filter_by(role='Participant').count(),
        'total_sports': Sport.query.count(),
        'total_teams': Team.query.count()
    }
    
    return render_template('admin/dashboard.html', pending_users=pending, users=all_users, sports=sports, coaches=coaches, stats=stats)

@app.route('/admin/action/<int:user_id>/<action>')
@login_required
def admin_user_action(user_id, action):
    if current_user.role != 'Admin': return redirect(url_for('home'))
    user = User.query.get(user_id)
    if action == 'approve': user.approval_status = 'Approved'
    elif action == 'block': user.is_blocked = True
    elif action == 'unblock': user.is_blocked = False
    elif action == 'delete': db.session.delete(user)
    db.session.commit()
    flash(f'Action {action} performed successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/edit_user/<int:user_id>', methods=['GET', 'POST'])
@login_required
def admin_edit_user(user_id):
    if current_user.role != 'Admin': return redirect(url_for('home'))
    user = User.query.get_or_404(user_id)
    if request.method == 'POST':
        user.name = request.form.get('name')
        user.email = request.form.get('email')
        if user.role == 'Participant':
            user.past_achievements = request.form.get('achievements')
        else:
            user.expertise = request.form.get('expertise')
        db.session.commit()
        flash(f'Profile of {user.name} updated successfully!', 'success')
        return redirect(url_for('admin_dashboard'))
    return render_template('admin/edit_user.html', user=user)

@app.route('/admin/add_sport', methods=['POST'])
@login_required
def add_sport():
    db.session.add(Sport(name=request.form.get('sport_name')))
    db.session.commit()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/assign_coach', methods=['POST'])
@login_required
def assign_coach():
    sport = Sport.query.get(request.form.get('sport_id'))
    sport.coach_id = request.form.get('coach_id')
    db.session.commit()
    return redirect(url_for('admin_dashboard'))

# ================= COACH DASHBOARD & TEAM MGT =================
@app.route('/coach/dashboard')
@login_required
def coach_dashboard():
    if current_user.role != 'Coach': return redirect(url_for('home'))
    my_sport = Sport.query.filter_by(coach_id=current_user.id).first()
    pending = User.query.filter_by(role='Participant', approval_status='Pending').all()
    my_teams = Team.query.filter_by(coach_id=current_user.id).all() if my_sport else []
    approved_players = [p for p in my_sport.participants if p.approval_status == 'Approved'] if my_sport else []
        
    return render_template('coach/dashboard.html', my_sport=my_sport, pending=pending, teams=my_teams, players=approved_players)

@app.route('/coach/create_team', methods=['POST'])
@login_required
def create_team():
    my_sport = Sport.query.filter_by(coach_id=current_user.id).first()
    db.session.add(Team(name=request.form.get('team_name'), sport_id=my_sport.id, coach_id=current_user.id))
    db.session.commit()
    flash('Team created! Now add players to it.', 'success')
    return redirect(url_for('coach_dashboard'))

@app.route('/coach/manage_team/<int:team_id>', methods=['GET', 'POST'])
@login_required
def manage_team(team_id):
    if current_user.role != 'Coach': return redirect(url_for('home'))
    team = Team.query.get_or_404(team_id)
    my_sport = Sport.query.filter_by(coach_id=current_user.id).first()
    
    # Players who are approved for this sport and NOT already in this team
    available_players = [p for p in my_sport.participants if p.approval_status == 'Approved' and p not in team.players]
    
    if request.method == 'POST':
        player_id = request.form.get('player_id')
        action = request.form.get('action')
        player = User.query.get(player_id)
        if action == 'add':
            team.players.append(player)
            flash(f'{player.name} added to the team!', 'success')
        elif action == 'remove':
            team.players.remove(player)
            flash(f'{player.name} removed from the team.', 'info')
        db.session.commit()
        return redirect(url_for('manage_team', team_id=team.id))
        
    return render_template('coach/manage_team.html', team=team, available_players=available_players)

@app.route('/coach/add_event', methods=['POST'])
@login_required
def add_event():
    my_sport = Sport.query.filter_by(coach_id=current_user.id).first()
    ev = Event(title=request.form.get('title'), description=request.form.get('desc'), date=request.form.get('date'), sport_id=my_sport.id)
    db.session.add(ev)
    db.session.commit()
    flash('Event scheduled!', 'success')
    return redirect(url_for('coach_dashboard'))

@app.route('/coach/approve/<int:user_id>')
@login_required
def coach_approve(user_id):
    user = User.query.get(user_id)
    user.approval_status = 'Approved'
    db.session.commit()
    return redirect(url_for('coach_dashboard'))

# ================= PARTICIPANT DASHBOARD =================
@app.route('/participant/dashboard')
@login_required
def participant_dashboard():
    if current_user.role != 'Participant': return redirect(url_for('home'))
    all_sports = Sport.query.all()
    available = [s for s in all_sports if s not in current_user.registered_sports]
    return render_template('participant/dashboard.html', my_sports=current_user.registered_sports, available_sports=available)

@app.route('/participant/enroll/<int:sport_id>', methods=['POST'])
@login_required
def enroll_sport(sport_id):
    if len(current_user.registered_sports) >= 2:
        flash('Max 2 sports allowed!', 'danger')
    else:
        sport = Sport.query.get(sport_id)
        current_user.registered_sports.append(sport)
        db.session.commit()
        flash(f'Enrolled in {sport.name}!', 'success')
    return redirect(url_for('participant_dashboard'))

if __name__ == '__main__':
    app.run(debug=True)