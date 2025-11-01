
from flask import Blueprint, render_template, redirect, get_flashed_messages, request, jsonify, flash
from . import db
from .models import User_regs, StudentLog
from sqlalchemy.sql import func
from datetime import datetime
import pytz

user = Blueprint('user', __name__)

@user.route('/userside', methods=['GET', 'POST'])
def log_activity():
    if request.method == 'POST':
        student_id = request.form['text']
        student_log = request.form['log']
        found_student = User_regs.query.filter_by(student_id=student_id).first()

        if found_student:
            try:
                successful_log = StudentLog(activity=student_log, user_id=student_id)
                db.session.add(successful_log)
                db.session.commit()
                flash("Time in successful!", category ="success")
                return redirect("/userlanding")
            except Exception as e:
                print(f"Error {e}")
                flash(f"Error: {e}", category = "error")
                return redirect("/userlanding")
        else:
            print("error")
            flash("No student found with the provided ID",category = "error")
            return redirect("/userlanding")

    return render_template('userside.html')


@user.route('/timeout', methods=['GET', 'POST'])
def time_out_activity():
    local_timezone = pytz.timezone('Asia/Manila')

    active_log = None
    if request.method == 'POST':
        user_id = request.form['text']
        found_student = User_regs.query.filter_by(student_id=user_id).first()

        if found_student:
            active_log = StudentLog.query.filter_by(user_id=user_id, time_out=None).order_by(StudentLog.timestamp.desc()).first()

            if active_log:
                try:
                    active_log.time_out = datetime.now(local_timezone)


                    db.session.commit()
                    flash("Time out successful!", category ="success")
                    return redirect("/userlanding")
                except Exception as e:
                    print(f"Error {e}")
                    flash(f"Error: {e}", category = "error")
                    return redirect("/userlanding")
                else:
                    flash("Error: No active time in found for the user.", category =  "error")
                    return redirect("/userlanding")
        else:
            flash("No student found with the provided ID", category = "error")
            return redirect("/userlanding")

    return render_template('timeout.html', active_log=active_log)


@user.route('/userlanding', methods=['GET'])
def landing():
    messages = get_flashed_messages(with_categories=True)
    return render_template('userlanding.html', messages=messages)

