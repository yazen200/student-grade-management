# Student Grade Management System (学生成绩管理系统)

A lightweight Flask web application for teachers to record/manage grades and for students to look up scores, with mobile-friendly views.

基于 Flask 的轻量级学生成绩管理系统，支持教师录入与管理成绩、学生查询成绩，并适配移动端浏览。

## Features | 功能特点
* Role selection (Teacher / Student) / 身份选择（教师端 / 学生端）
* Weighted grade entry & class stats (Midterm 20%, Final 40%, Homework 20%, Lab 20%) / 加权成绩录入与班级统计（期中 20%、期末 40%、平时 20%、实验 20%）
* Student score lookup & total grade calculation / 按学号查询成绩与总成绩计算

## Screenshots | 界面预览
* **Role Selection | 身份选择**
  ![Role Selection](screenshots/role-select.png)

* **Teacher Portal | 教师端管理**
  ![Teacher Portal](screenshots/teacher-portal.png)

* **Student Lookup | 学生成绩查询**
  ![Student Lookup](screenshots/student-lookup.png)

* **Grade Result | 成绩查询结果**
  ![Grade Result](screenshots/student-result.png)

## Run Locally | 本地运行
```bash
pip install -r requirements.txt
python mobile_app.py
