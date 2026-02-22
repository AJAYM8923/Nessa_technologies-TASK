📌 Task Management Application with Completion Report

A role-based Task Management Application built using Python, Django, and Django REST Framework, enhanced with JWT Authentication and a custom Admin Panel.

This system allows Admins to assign tasks to users and requires users to submit a Completion Report and Worked Hours when marking tasks as completed.

🚀 Features
🔐 Authentication

JWT-based authentication using djangorestframework-simplejwt

Secure login via username & password

Token-based access for APIs

👥 Roles & Permissions
🟣 SuperAdmin

Create, update, delete Users

Create, update, delete Admins

Assign Users to Admins

View and manage all tasks

View all completion reports

Full system access

🔵 Admin

Create and assign tasks to their users

View and manage tasks of assigned users

View task completion reports

Cannot manage user roles

🟢 User

View assigned tasks

Update task status

When marking task as Completed, must submit:

Completion Report

Worked Hours

Can only interact with their own tasks


🛠 Tech Stack

Python 3.x

Django

Django REST Framework

Simple JWT

SQLite

HTML (Django Templates)

👨‍💻 Author

Ajay M
