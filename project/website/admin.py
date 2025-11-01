from flask import Blueprint, render_template, redirect, request, jsonify, flash, url_for,  send_file
from . import db, mail
from .models import User_regs, StudentLog, Admin
import qrcode
from io import BytesIO
import base64
from sqlalchemy.sql import func
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, login_required,logout_user, current_user
from flask_mail import Mail, Message
from itsdangerous import URLSafeTimedSerializer  # Import the URLSafeTimedSerializer
import pdfkit
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
# from flask import request, send_file
from datetime import datetime, date, timedelta




admin = Blueprint('admin', __name__)
def generateCode(text: str, imh_name: str = 'QRcode.png') -> any:
    code = qrcode.QRCode(
        version=1,
        box_size=10,
        border=4
    )
    code.add_data(text)
    code.make(fit=True)
    img = code.make_image(fill_color='black', back_color='white')
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    qrCode = f"data:image/png;base64,{base64.b64encode(buffer.getvalue()).decode()}"
    return qrCode




@admin.route('/studentlogs')
@admin.route('/', methods=['GET', 'POST'])
@login_required

def studentlogs():
    if request.method == 'POST':
        search_query = request.form.get('search', '').strip().lower()
        if search_query:
            logs = StudentLog.query.filter(StudentLog.activity.ilike(f'%{search_query}%')).all()
        else:
            logs = StudentLog.query.all()
    else:
        search_query = request.args.get('search', '').strip().lower()
        if search_query:
            logs = StudentLog.query.filter(StudentLog.activity.ilike(f'%{search_query}%')).all()
        else:
            logs = StudentLog.query.all()
    return render_template('studentlogs.html', logs=logs)


@admin.route('/studentregs', methods=['GET', 'POST'])
@login_required

def studentregs():
    if request.method == 'POST':
        full_name = request.form.get('full_name')
        id_number = request.form.get('id_number')
        user_look_up = User_regs.query.filter_by(fullname=full_name).first()

        if user_look_up:
            print("NOOOOOOOOO")
            return redirect("/studentregs")
        else:
            user = User_regs(fullname=full_name, student_id=id_number)
            db.session.add(user)
            db.session.commit()
            return redirect("/studentregs")
    else:
        search_query = request.args.get('search', '').strip().lower()
        if search_query:
            # Filter students based on search query
            users = User_regs.query.filter(User_regs.fullname.ilike(f'%{search_query}%'), User_regs.archived.is_(False)).all()
        else:
            # Fetch all non-archived students
            users = User_regs.query.filter_by(archived=False).all()
        return render_template('studentregs.html', users=users)

    
@admin.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id: int):
    user = User_regs.query.get_or_404(id)
    if request.method == "POST":
        fullname = request.form['name']
        student_id = request.form['id']
        user_look_up = User_regs.query.filter(User_regs.fullname == fullname, User_regs.student_id == student_id).first()
        
        if user_look_up and user_look_up.id != user.id:
            print("User with the same full name and student ID already exists")
            return "User with the same full name and student ID already exists"

        user.fullname = fullname
        user.student_id = student_id
        try:
            db.session.commit()
            return redirect("/studentregs")
        except Exception as e:
            return f"Error: {e}"
    else:
        return render_template("studentregs.html", user=user)
  




@admin.route('/generateqr', methods=['GET', 'POST'])
@login_required

def qr_generator():
    # Fetch only active (non-archived) students
    students = User_regs.query.filter_by(archived=False).with_entities(User_regs.student_id).all()
    student_ids = [student[0] for student in students]
    qr_code = ''
    message = ''
    if request.method == 'POST':
        codeText = request.form.get('student_id')
        if codeText:
            qr_code = generateCode(codeText)
        else:
            message = 'Please select a student ID to generate code '
    return render_template('generateqr.html', message=message, generateCode=qr_code, student_ids=student_ids)



@admin.route('/archive/<int:id>', methods=['POST'])
def archive_student(id):
    user = User_regs.query.get_or_404(id)
    try:
        user.archived = True
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@admin.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')  # Make sure this matches the form field
        password = request.form.get('password')  # Make sure this matches the form field
        admin = Admin.query.filter_by(email=email).first()
        
        if admin:
            if check_password_hash(admin.password, password):
                login_user(admin, remember=True)
                flash("Logged in successfully", category='success')
                return redirect('/studentlogs')
            else:
                flash('Wrong password', category='error')
        else:
            flash('Admin not found', category='error')
    
    return render_template("login.html", admin=current_user)

@admin.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('admin.login'))

@admin.route('/signup', methods=['GET', 'POST'])
def sign_up(): 
    if request.method == 'POST':
        email = request.form.get('email')
        first_name = request.form.get('first_name')
        password1 = request.form.get('password1')
        password2 = request.form.get('password2')

        admin = Admin.query.filter_by(email=email).first()

        if admin:
            flash("Email already exist", category="error")
        elif len(email) < 4:
            flash("Email too short", category='error')
        elif len(first_name) < 2:
            flash("First name too short", category='error')
        elif password1 != password2:
            flash("Passwords don't match", category='error')
        elif len(password1) < 7:
            flash("Password too short", category='error')
        else:
            # Create new user with default hash method 'pbkdf2:sha256'
            new_admin = Admin(email=email, first_name=first_name, password=generate_password_hash(password1))
            db.session.add(new_admin )
            db.session.commit()
            login_user(new_admin, remember=True)

            flash("Account created successfully", category='success')
            return redirect('/studentlogs')

    return render_template("signup.html", admin = current_user)

serializer = URLSafeTimedSerializer('METCHHHH')

# Your existing routes and functions...

@admin.route('/forgotpasswordlink', methods=['GET', 'POST'])
def send_reset_email():
    if request.method == 'POST':  
        email = request.form.get('email')
        admin = Admin.query.filter_by(email=email).first()

        if admin:
            # Generate a unique token for password reset
            token = serializer.dumps(email, salt='password-reset')

            # Construct the reset password link with the token
            reset_link = url_for('admin.reset_password', token=token, _external=True)

            # Create the email body
            email_body = f"Click the following link to reset your password: {reset_link}"

            # Send the email
            msg = Message('Password Reset Request', sender='Nehemiahdamian@gmail.com', recipients=[email])
            msg.body = email_body
            mail.send(msg)

            flash("An email with instructions to reset your password has been sent.", category='success')
            return redirect('/login')
        else:
            flash("Email address not found in the database", category='error')
    
    return render_template('forgotpasswordlink.html')



@admin.route('/forgotpassword/<token>', methods=['GET', 'POST'])
def reset_password(token):
    try:
        # Decrypt the token to get the email
        email = serializer.loads(token, salt='password-reset', max_age=3600)
    except:
        flash("The password reset link is invalid or has expired.", category='error')
        return redirect('/forgotpasswordlink')

    if request.method == 'POST':
        # Get the new password from the form
        new_password = request.form.get('new_password')

        # Find the admin by email
        admin = Admin.query.filter_by(email=email).first()

        if admin:
        
            # Update the password
            admin.password = generate_password_hash(new_password)

            # Commit the changes to the database
            db.session.commit()

            flash("Your password has been reset successfully.", category='success')
            return redirect('/login')
        else:
            flash("Admin not found.", category='error')
            return redirect('/forgotpasswordlink')

    return render_template('forgotpassword.html')




from flask import request, send_file
from datetime import date, datetime
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph

@admin.route('/generate_pdf')
def generate_pdf():
    # Get start and end dates from request parameters
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    # Validate and parse dates
    try:
        start_date = date.fromisoformat(start_date)
        end_date = date.fromisoformat(end_date)
        # Include the entire end date by setting it to the end of the day
        end_date = datetime.combine(end_date, datetime.max.time())
    except ValueError:
        # Handle invalid date format
        return "Invalid date format", 400

    # Fetch logs within the specified date range
    if start_date and end_date:
        logs = StudentLog.query.filter(
            StudentLog.timestamp >= start_date,
            StudentLog.timestamp <= end_date
        ).all()
    else:
        # If start and end dates are not provided, fetch all logs
        logs = StudentLog.query.all()

    # Generate PDF for the filtered logs
    pdf_buffer = generate_pdf_for_logs(logs)

    # Return the PDF file as response
    return send_file(pdf_buffer, as_attachment=True, download_name='student_logs.pdf')

def generate_pdf_for_logs(logs):
    # Create a BytesIO object to hold the PDF content
    pdf_buffer = BytesIO()

    # Create a new PDF document
    doc = SimpleDocTemplate(pdf_buffer, pagesize=letter)

    # Get styles
    styles = getSampleStyleSheet()
    title_style = styles['Title']

    # Create a title paragraph
    title = Paragraph("Student Logs Report", title_style)

    # Create a table to hold the data
    data = [['ID', 'Activity', 'Timestamp', 'Time out', 'Student Name', 'Student ID']]
    for log in logs:
        data.append([log.id, log.activity, log.timestamp, log.time_out, log.user.fullname, log.user_id])

    # Define table style
    style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ])

    # Create table object
    table = Table(data)

    # Apply style to table
    table.setStyle(style)

    # Build the PDF document with the title and table
    doc.build([title, table])

    # Move the cursor to the beginning of the BytesIO object
    pdf_buffer.seek(0)

    return pdf_buffer
