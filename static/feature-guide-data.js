window.FEATURE_GUIDE = {
  "features": [
    {
      "id": "auth",
      "name": "登入與身分驗證",
      "group": "系統",
      "summary": "驗證帳密與身分，建立登入工作階段。",
      "routes": [
        {
          "url": "/api/auth/login",
          "methods": [
            "POST"
          ],
          "file": "app.py",
          "line": 1003,
          "function": "auth_login",
          "tables": [
            {
              "name": "users",
              "file": "app.py",
              "line": 1043,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 1043,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "departments",
              "file": "app.py",
              "line": 1043,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            },
            {
              "name": "users",
              "file": "app.py",
              "line": 1069,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 1003,
              "function": "auth_login"
            },
            {
              "file": "app.py",
              "line": 998,
              "function": "_clear_login_failures"
            },
            {
              "file": "app.py",
              "line": 994,
              "function": "_record_login_failure"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 986,
              "function": "_login_too_many"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/auth/logout",
          "methods": [
            "GET",
            "POST"
          ],
          "file": "app.py",
          "line": 1159,
          "function": "auth_logout",
          "tables": [],
          "files": [
            {
              "file": "app.py",
              "line": 1159,
              "function": "auth_logout"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/auth/me",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 1166,
          "function": "auth_me",
          "tables": [],
          "files": [
            {
              "file": "app.py",
              "line": 1166,
              "function": "auth_me"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/visitor/register",
          "methods": [
            "POST"
          ],
          "file": "app.py",
          "line": 1197,
          "function": "register_visitor",
          "tables": [
            {
              "name": "visitor_logs",
              "file": "app.py",
              "line": 1221,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3911
                },
                {
                  "file": "init_db.py",
                  "line": 335
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 1197,
              "function": "register_visitor"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            }
          ],
          "storage": []
        }
      ],
      "frontend": [
        {
          "file": "static/index.html",
          "line": 2239
        },
        {
          "file": "static/index.html",
          "line": 2732
        },
        {
          "file": "static/index.html",
          "line": 2916
        },
        {
          "file": "static/login.html",
          "line": 422
        },
        {
          "file": "static/login.html",
          "line": 475
        },
        {
          "file": "static/js/admin-core.js",
          "line": 194
        },
        {
          "file": "static/js/admin-core.js",
          "line": 227
        },
        {
          "file": "static/js/admin-core.js",
          "line": 2565
        },
        {
          "file": "static/js/admin-workbench.js",
          "line": 112
        },
        {
          "file": "static/js/admin-workbench.js",
          "line": 259
        },
        {
          "file": "static/js/campus-shell.js",
          "line": 108
        },
        {
          "file": "static/js/events-admin.js",
          "line": 242
        },
        {
          "file": "static/js/nav-guard.js",
          "line": 15
        }
      ]
    },
    {
      "id": "dashboard",
      "name": "學生首頁與請假",
      "group": "學習",
      "summary": "整合學習資訊，送出請假並由有權限的人員審核。",
      "routes": [
        {
          "url": "/api/student/dashboard",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 4658,
          "function": "get_student_dashboard",
          "tables": [
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 120,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 129,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 140,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 97,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 136,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "course_map",
              "file": "app.py",
              "line": 4463,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1358
                },
                {
                  "file": "init_db.py",
                  "line": 84
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 4641,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 215,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 237,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "assignments",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 258
                },
                {
                  "file": "init_db.py",
                  "line": 546
                }
              ]
            },
            {
              "name": "assignment_submissions",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 287
                },
                {
                  "file": "init_db.py",
                  "line": 561
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 192,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 234,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 273,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 287,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 301,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 315,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 324,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 332,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 4658,
              "function": "get_student_dashboard"
            },
            {
              "file": "app.py",
              "line": 4444,
              "function": "get_attendance_source"
            },
            {
              "file": "attendance/sources.py",
              "line": 86,
              "function": "MySQLAttendanceSource"
            },
            {
              "file": "attendance/sources.py",
              "line": 43,
              "function": "_normalize"
            },
            {
              "file": "app.py",
              "line": 4599,
              "function": "moodle_error_message"
            },
            {
              "file": "app.py",
              "line": 4754,
              "function": "leave_days"
            },
            {
              "file": "app.py",
              "line": 4457,
              "function": "current_attendance_semester"
            },
            {
              "file": "app.py",
              "line": 1262,
              "function": "current_academic_term"
            },
            {
              "file": "app.py",
              "line": 4462,
              "function": "course_semester_hours"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 4453,
              "function": "course_weekly_hours"
            },
            {
              "file": "app.py",
              "line": 2173,
              "function": "load_course_map"
            },
            {
              "file": "app.py",
              "line": 4745,
              "function": "leave_approval_stages"
            },
            {
              "file": "moodle_sync/assignments.py",
              "line": 90,
              "function": "MoodleMergedSource"
            },
            {
              "file": "moodle_sync/assignments.py",
              "line": 68,
              "function": "get_cached_assignments"
            },
            {
              "file": "moodle_sync/assignments.py",
              "line": 37,
              "function": "fetch_assignments"
            },
            {
              "file": "moodle_sync/assignments.py",
              "line": 24,
              "function": "short_course_name"
            },
            {
              "file": "moodle_sync/assignments.py",
              "line": 30,
              "function": "_is_submitted"
            },
            {
              "file": "attendance/policy.py",
              "line": 39,
              "function": "summarize_attendance"
            },
            {
              "file": "attendance/policy.py",
              "line": 27,
              "function": "record_semester"
            },
            {
              "file": "attendance/policy.py",
              "line": 23,
              "function": "_round"
            },
            {
              "file": "attendance/policy.py",
              "line": 15,
              "function": "_number"
            },
            {
              "file": "dashboard/summary.py",
              "line": 101,
              "function": "build_dashboard"
            },
            {
              "file": "dashboard/summary.py",
              "line": 94,
              "function": "summarize_leave"
            },
            {
              "file": "dashboard/summary.py",
              "line": 67,
              "function": "summarize_assignments"
            },
            {
              "file": "dashboard/summary.py",
              "line": 57,
              "function": "summarize_announcements"
            },
            {
              "file": "dashboard/summary.py",
              "line": 36,
              "function": "summarize_schedule"
            },
            {
              "file": "dashboard/summary.py",
              "line": 16,
              "function": "_class_item"
            },
            {
              "file": "app.py",
              "line": 4640,
              "function": "student_class_name"
            },
            {
              "file": "app.py",
              "line": 4608,
              "function": "moodle_status_for"
            },
            {
              "file": "app.py",
              "line": 4584,
              "function": "get_dashboard_source"
            },
            {
              "file": "dashboard/sources.py",
              "line": 63,
              "function": "PersonalScheduleSnapshotSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 178,
              "function": "MySQLDashboardSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 81,
              "function": "_fmt"
            },
            {
              "file": "app.py",
              "line": 4647,
              "function": "parse_dashboard_now"
            },
            {
              "file": "app.py",
              "line": 2190,
              "function": "current_student_id"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/student/announcements/<int:announcement_id>/read",
          "methods": [
            "POST"
          ],
          "file": "app.py",
          "line": 4716,
          "function": "mark_announcement_read",
          "tables": [
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 215,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 237,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "assignments",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 258
                },
                {
                  "file": "init_db.py",
                  "line": 546
                }
              ]
            },
            {
              "name": "assignment_submissions",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 287
                },
                {
                  "file": "init_db.py",
                  "line": 561
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 192,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 234,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 273,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 287,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 301,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 315,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 324,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 332,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 4716,
              "function": "mark_announcement_read"
            },
            {
              "file": "app.py",
              "line": 4584,
              "function": "get_dashboard_source"
            },
            {
              "file": "dashboard/sources.py",
              "line": 63,
              "function": "PersonalScheduleSnapshotSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 178,
              "function": "MySQLDashboardSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 81,
              "function": "_fmt"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/student/leave-requests/day-schedule",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 4777,
          "function": "leave_request_day_schedule",
          "tables": [
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 215,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 237,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "assignments",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 258
                },
                {
                  "file": "init_db.py",
                  "line": 546
                }
              ]
            },
            {
              "name": "assignment_submissions",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 287
                },
                {
                  "file": "init_db.py",
                  "line": 561
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 192,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 234,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 273,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 287,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 301,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 315,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 324,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 332,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 4641,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 4777,
              "function": "leave_request_day_schedule"
            },
            {
              "file": "app.py",
              "line": 4584,
              "function": "get_dashboard_source"
            },
            {
              "file": "dashboard/sources.py",
              "line": 63,
              "function": "PersonalScheduleSnapshotSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 178,
              "function": "MySQLDashboardSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 81,
              "function": "_fmt"
            },
            {
              "file": "app.py",
              "line": 4640,
              "function": "student_class_name"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/student/leave-requests",
          "methods": [
            "POST"
          ],
          "file": "app.py",
          "line": 4809,
          "function": "submit_leave_request",
          "tables": [
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 215,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 237,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "assignments",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 258
                },
                {
                  "file": "init_db.py",
                  "line": 546
                }
              ]
            },
            {
              "name": "assignment_submissions",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 287
                },
                {
                  "file": "init_db.py",
                  "line": 561
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 192,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 234,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 273,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 287,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 301,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 315,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 324,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 332,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 4809,
              "function": "submit_leave_request"
            },
            {
              "file": "app.py",
              "line": 4584,
              "function": "get_dashboard_source"
            },
            {
              "file": "dashboard/sources.py",
              "line": 63,
              "function": "PersonalScheduleSnapshotSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 178,
              "function": "MySQLDashboardSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 81,
              "function": "_fmt"
            },
            {
              "file": "app.py",
              "line": 121,
              "function": "save_uploaded_file"
            },
            {
              "file": "app.py",
              "line": 118,
              "function": "allowed_file"
            },
            {
              "file": "app.py",
              "line": 4745,
              "function": "leave_approval_stages"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/student/leave-requests/<int:leave_id>",
          "methods": [
            "DELETE"
          ],
          "file": "app.py",
          "line": 4890,
          "function": "cancel_leave_request",
          "tables": [
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 215,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 237,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "assignments",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 258
                },
                {
                  "file": "init_db.py",
                  "line": 546
                }
              ]
            },
            {
              "name": "assignment_submissions",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 287
                },
                {
                  "file": "init_db.py",
                  "line": 561
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 192,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 234,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 273,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 287,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 301,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 315,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 324,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 332,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 4890,
              "function": "cancel_leave_request"
            },
            {
              "file": "app.py",
              "line": 4584,
              "function": "get_dashboard_source"
            },
            {
              "file": "dashboard/sources.py",
              "line": 63,
              "function": "PersonalScheduleSnapshotSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 178,
              "function": "MySQLDashboardSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 81,
              "function": "_fmt"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/leave-requests/review",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 4897,
          "function": "list_leave_requests_for_review",
          "tables": [
            {
              "name": "students",
              "file": "app.py",
              "line": 4450,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 215,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 237,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "assignments",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 258
                },
                {
                  "file": "init_db.py",
                  "line": 546
                }
              ]
            },
            {
              "name": "assignment_submissions",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 287
                },
                {
                  "file": "init_db.py",
                  "line": 561
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 192,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 234,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 273,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 287,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 301,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 315,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 324,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 332,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2670,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 4897,
              "function": "list_leave_requests_for_review"
            },
            {
              "file": "app.py",
              "line": 4754,
              "function": "leave_days"
            },
            {
              "file": "app.py",
              "line": 4745,
              "function": "leave_approval_stages"
            },
            {
              "file": "app.py",
              "line": 4751,
              "function": "leave_role_rank"
            },
            {
              "file": "app.py",
              "line": 4449,
              "function": "list_students"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 4584,
              "function": "get_dashboard_source"
            },
            {
              "file": "dashboard/sources.py",
              "line": 63,
              "function": "PersonalScheduleSnapshotSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 178,
              "function": "MySQLDashboardSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 81,
              "function": "_fmt"
            },
            {
              "file": "app.py",
              "line": 4759,
              "function": "reviewable_student_ids"
            },
            {
              "file": "app.py",
              "line": 2669,
              "function": "_get_class_student_ids"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/leave-requests/<int:leave_id>/review",
          "methods": [
            "POST"
          ],
          "file": "app.py",
          "line": 4929,
          "function": "review_leave_request",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2670,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 215,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 237,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "assignments",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 258
                },
                {
                  "file": "init_db.py",
                  "line": 546
                }
              ]
            },
            {
              "name": "assignment_submissions",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 287
                },
                {
                  "file": "init_db.py",
                  "line": 561
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 192,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 234,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 273,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 287,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 301,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 315,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 324,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 332,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 4929,
              "function": "review_leave_request"
            },
            {
              "file": "app.py",
              "line": 4765,
              "function": "notify_leave_result"
            },
            {
              "file": "attendance/notify.py",
              "line": 73,
              "function": "get_mailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 32,
              "function": "ConsoleMailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 46,
              "function": "SmtpMailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 27,
              "function": "campus_email"
            },
            {
              "file": "app.py",
              "line": 4751,
              "function": "leave_role_rank"
            },
            {
              "file": "app.py",
              "line": 4754,
              "function": "leave_days"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 4745,
              "function": "leave_approval_stages"
            },
            {
              "file": "app.py",
              "line": 4759,
              "function": "reviewable_student_ids"
            },
            {
              "file": "app.py",
              "line": 2669,
              "function": "_get_class_student_ids"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 4584,
              "function": "get_dashboard_source"
            },
            {
              "file": "dashboard/sources.py",
              "line": 63,
              "function": "PersonalScheduleSnapshotSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 178,
              "function": "MySQLDashboardSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 81,
              "function": "_fmt"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        }
      ],
      "frontend": [
        {
          "file": "static/index.html",
          "line": 715
        },
        {
          "file": "static/index.html",
          "line": 2594
        },
        {
          "file": "static/index.html",
          "line": 2612
        },
        {
          "file": "static/index.html",
          "line": 2676
        },
        {
          "file": "static/index.html",
          "line": 2728
        },
        {
          "file": "static/index.html",
          "line": 2754
        },
        {
          "file": "static/index.html",
          "line": 2765
        },
        {
          "file": "static/index.html",
          "line": 2802
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 65
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 430
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 491
        }
      ]
    },
    {
      "id": "course",
      "name": "修業進度與擋修",
      "group": "學習",
      "summary": "比對已修科目與先修規則，計算修業進度與擋修影響。",
      "routes": [
        {
          "url": "/api/courses",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 2217,
          "function": "get_all_courses",
          "tables": [],
          "files": [
            {
              "file": "app.py",
              "line": 2217,
              "function": "get_all_courses"
            },
            {
              "file": "app.py",
              "line": 2173,
              "function": "load_course_map"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/courses/check",
          "methods": [
            "POST",
            "GET"
          ],
          "file": "app.py",
          "line": 2226,
          "function": "check_courses_prerequisites",
          "tables": [
            {
              "name": "student_credits",
              "file": "app.py",
              "line": 2182,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2454
                },
                {
                  "file": "init_db.py",
                  "line": 104
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 2226,
              "function": "check_courses_prerequisites"
            },
            {
              "file": "app.py",
              "line": 2179,
              "function": "load_student_credits"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 2198,
              "function": "hide_untaken_demo_courses"
            },
            {
              "file": "app.py",
              "line": 2206,
              "function": "summarize_credits"
            },
            {
              "file": "app.py",
              "line": 2190,
              "function": "current_student_id"
            },
            {
              "file": "app.py",
              "line": 2173,
              "function": "load_course_map"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/student/courses/personalized",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 2308,
          "function": "get_personalized_courses",
          "tables": [
            {
              "name": "student_credits",
              "file": "app.py",
              "line": 2182,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2454
                },
                {
                  "file": "init_db.py",
                  "line": 104
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 2308,
              "function": "get_personalized_courses"
            },
            {
              "file": "app.py",
              "line": 2206,
              "function": "summarize_credits"
            },
            {
              "file": "app.py",
              "line": 2179,
              "function": "load_student_credits"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 2173,
              "function": "load_course_map"
            },
            {
              "file": "app.py",
              "line": 2190,
              "function": "current_student_id"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/courses/what-if",
          "methods": [
            "POST"
          ],
          "file": "app.py",
          "line": 2417,
          "function": "what_if_course_failed",
          "tables": [],
          "files": [
            {
              "file": "app.py",
              "line": 2417,
              "function": "what_if_course_failed"
            },
            {
              "file": "app.py",
              "line": 2173,
              "function": "load_course_map"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            }
          ],
          "storage": []
        }
      ],
      "frontend": [
        {
          "file": "static/index.html",
          "line": 2993
        },
        {
          "file": "static/index.html",
          "line": 2994
        },
        {
          "file": "static/index.html",
          "line": 3985
        },
        {
          "file": "static/js/campus-features.js",
          "line": 288
        }
      ]
    },
    {
      "id": "retake",
      "name": "重補修推薦",
      "group": "學習",
      "summary": "比對未通過科目與開課班別，排除課表衝突並提供修課建議。",
      "routes": [
        {
          "url": "/api/admin/notify/retake",
          "methods": [
            "POST"
          ],
          "file": "retake/__init__.py",
          "line": 62,
          "function": "notify_retake",
          "tables": [
            {
              "name": "notification_log",
              "file": "app.py",
              "line": 3897,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2030
                },
                {
                  "file": "init_db.py",
                  "line": 854
                }
              ]
            },
            {
              "name": "notification_log",
              "file": "app.py",
              "line": 3906,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2030
                },
                {
                  "file": "init_db.py",
                  "line": 854
                }
              ]
            },
            {
              "name": "student_credits",
              "file": "app.py",
              "line": 2182,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2454
                },
                {
                  "file": "init_db.py",
                  "line": 104
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 4450,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            }
          ],
          "files": [
            {
              "file": "retake/__init__.py",
              "line": 62,
              "function": "notify_retake"
            },
            {
              "file": "app.py",
              "line": 3895,
              "function": "already_notified"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 3904,
              "function": "mark_notified"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "retake/__init__.py",
              "line": 51,
              "function": "notifications_for"
            },
            {
              "file": "retake/__init__.py",
              "line": 32,
              "function": "recommendations_for"
            },
            {
              "file": "app.py",
              "line": 2173,
              "function": "load_course_map"
            },
            {
              "file": "app.py",
              "line": 2179,
              "function": "load_student_credits"
            },
            {
              "file": "retake/__init__.py",
              "line": 28,
              "function": "_error"
            },
            {
              "file": "app.py",
              "line": 4449,
              "function": "list_students"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/student/retake-recommendations",
          "methods": [
            "GET"
          ],
          "file": "retake/__init__.py",
          "line": 109,
          "function": "my_recommendations",
          "tables": [
            {
              "name": "student_credits",
              "file": "app.py",
              "line": 2182,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2454
                },
                {
                  "file": "init_db.py",
                  "line": 104
                }
              ]
            }
          ],
          "files": [
            {
              "file": "retake/__init__.py",
              "line": 109,
              "function": "my_recommendations"
            },
            {
              "file": "retake/__init__.py",
              "line": 28,
              "function": "_error"
            },
            {
              "file": "retake/__init__.py",
              "line": 32,
              "function": "recommendations_for"
            },
            {
              "file": "app.py",
              "line": 2173,
              "function": "load_course_map"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 2179,
              "function": "load_student_credits"
            }
          ],
          "storage": []
        }
      ],
      "frontend": [
        {
          "file": "static/admin-core.html",
          "line": 1459
        },
        {
          "file": "static/admin.html",
          "line": 1566
        },
        {
          "file": "static/js/admin-core.js",
          "line": 2629
        },
        {
          "file": "static/js/retake.js",
          "line": 12
        },
        {
          "file": "static/js/retake.js",
          "line": 22
        },
        {
          "file": "static/js/retake.js",
          "line": 109
        }
      ]
    },
    {
      "id": "plan",
      "name": "選課檢查",
      "group": "學習",
      "summary": "讀取開課資料，檢查所選課程的限制與衝突。",
      "routes": [
        {
          "url": "/api/campus/course-plan/offerings",
          "methods": [
            "GET"
          ],
          "file": "campus/courses_ext.py",
          "line": 108,
          "function": "list_offerings",
          "tables": [
            {
              "name": "student_credits",
              "file": "app.py",
              "line": 2182,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2454
                },
                {
                  "file": "init_db.py",
                  "line": 104
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/courses_ext.py",
              "line": 108,
              "function": "list_offerings"
            },
            {
              "file": "campus/courses_ext.py",
              "line": 152,
              "function": "block_reason"
            },
            {
              "file": "campus/courses_ext.py",
              "line": 38,
              "function": "offerings_with_course"
            },
            {
              "file": "campus/courses_ext.py",
              "line": 33,
              "function": "slot_text"
            },
            {
              "file": "app.py",
              "line": 2173,
              "function": "load_course_map"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/courses_ext.py",
              "line": 99,
              "function": "student_passed_ids"
            },
            {
              "file": "campus/courses_ext.py",
              "line": 69,
              "function": "Passed"
            },
            {
              "file": "campus/courses_ext.py",
              "line": 52,
              "function": "_norm"
            },
            {
              "file": "app.py",
              "line": 2179,
              "function": "load_student_credits"
            },
            {
              "file": "app.py",
              "line": 2206,
              "function": "summarize_credits"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/course-plan/mine",
          "methods": [
            "GET"
          ],
          "file": "campus/courses_ext.py",
          "line": 123,
          "function": "my_plan",
          "tables": [],
          "files": [
            {
              "file": "campus/courses_ext.py",
              "line": 123,
              "function": "my_plan"
            }
          ],
          "storage": [
            "data/campus_store.json → course_plans"
          ]
        },
        {
          "url": "/api/campus/course-plan/mine",
          "methods": [
            "PUT"
          ],
          "file": "campus/courses_ext.py",
          "line": 131,
          "function": "save_my_plan",
          "tables": [
            {
              "name": "student_credits",
              "file": "app.py",
              "line": 2182,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2454
                },
                {
                  "file": "init_db.py",
                  "line": 104
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/courses_ext.py",
              "line": 131,
              "function": "save_my_plan"
            },
            {
              "file": "campus/courses_ext.py",
              "line": 178,
              "function": "evaluate_plan"
            },
            {
              "file": "app.py",
              "line": 2173,
              "function": "load_course_map"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/courses_ext.py",
              "line": 38,
              "function": "offerings_with_course"
            },
            {
              "file": "campus/courses_ext.py",
              "line": 33,
              "function": "slot_text"
            },
            {
              "file": "campus/courses_ext.py",
              "line": 99,
              "function": "student_passed_ids"
            },
            {
              "file": "campus/courses_ext.py",
              "line": 69,
              "function": "Passed"
            },
            {
              "file": "campus/courses_ext.py",
              "line": 52,
              "function": "_norm"
            },
            {
              "file": "app.py",
              "line": 2179,
              "function": "load_student_credits"
            },
            {
              "file": "app.py",
              "line": 2206,
              "function": "summarize_credits"
            }
          ],
          "storage": [
            "data/campus_store.json → course_plans"
          ]
        },
        {
          "url": "/api/campus/course-plan/check",
          "methods": [
            "POST"
          ],
          "file": "campus/courses_ext.py",
          "line": 163,
          "function": "check_plan",
          "tables": [
            {
              "name": "student_credits",
              "file": "app.py",
              "line": 2182,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2454
                },
                {
                  "file": "init_db.py",
                  "line": 104
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/courses_ext.py",
              "line": 163,
              "function": "check_plan"
            },
            {
              "file": "campus/courses_ext.py",
              "line": 69,
              "function": "Passed"
            },
            {
              "file": "campus/courses_ext.py",
              "line": 52,
              "function": "_norm"
            },
            {
              "file": "app.py",
              "line": 2173,
              "function": "load_course_map"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/courses_ext.py",
              "line": 178,
              "function": "evaluate_plan"
            },
            {
              "file": "campus/courses_ext.py",
              "line": 38,
              "function": "offerings_with_course"
            },
            {
              "file": "campus/courses_ext.py",
              "line": 33,
              "function": "slot_text"
            },
            {
              "file": "campus/courses_ext.py",
              "line": 99,
              "function": "student_passed_ids"
            },
            {
              "file": "app.py",
              "line": 2179,
              "function": "load_student_credits"
            },
            {
              "file": "app.py",
              "line": 2206,
              "function": "summarize_credits"
            }
          ],
          "storage": []
        }
      ],
      "frontend": [
        {
          "file": "static/js/campus-features.js",
          "line": 288
        },
        {
          "file": "static/js/campus-features.js",
          "line": 289
        },
        {
          "file": "static/js/campus-features.js",
          "line": 436
        },
        {
          "file": "static/js/campus-features.js",
          "line": 465
        }
      ]
    },
    {
      "id": "graduation",
      "name": "畢業門檻",
      "group": "學習",
      "summary": "彙整學分與證照，計算畢業門檻達成情形。",
      "routes": [
        {
          "url": "/api/student/graduation-audit",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 2380,
          "function": "graduation_audit",
          "tables": [
            {
              "name": "students",
              "file": "app.py",
              "line": 2392,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 215,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 237,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "assignments",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 258
                },
                {
                  "file": "init_db.py",
                  "line": 546
                }
              ]
            },
            {
              "name": "assignment_submissions",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 287
                },
                {
                  "file": "init_db.py",
                  "line": 561
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 192,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 234,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 273,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 287,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 301,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 315,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 324,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 332,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2501,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "departments",
              "file": "app.py",
              "line": 2501,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            },
            {
              "name": "student_credits",
              "file": "app.py",
              "line": 2182,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2454
                },
                {
                  "file": "init_db.py",
                  "line": 104
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 2380,
              "function": "graduation_audit"
            },
            {
              "file": "app.py",
              "line": 4584,
              "function": "get_dashboard_source"
            },
            {
              "file": "dashboard/sources.py",
              "line": 63,
              "function": "PersonalScheduleSnapshotSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 178,
              "function": "MySQLDashboardSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 81,
              "function": "_fmt"
            },
            {
              "file": "app.py",
              "line": 2173,
              "function": "load_course_map"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 4005,
              "function": "teacher_can_view_student"
            },
            {
              "file": "app.py",
              "line": 2500,
              "function": "_load_student_info"
            },
            {
              "file": "curriculum/audit.py",
              "line": 17,
              "function": "load_curriculum"
            },
            {
              "file": "curriculum/audit.py",
              "line": 54,
              "function": "audit"
            },
            {
              "file": "curriculum/audit.py",
              "line": 25,
              "function": "normalize"
            },
            {
              "file": "curriculum/audit.py",
              "line": 38,
              "function": "_best_requirement"
            },
            {
              "file": "curriculum/audit.py",
              "line": 48,
              "function": "_is_complete"
            },
            {
              "file": "curriculum/audit.py",
              "line": 30,
              "function": "_match_length"
            },
            {
              "file": "app.py",
              "line": 1262,
              "function": "current_academic_term"
            },
            {
              "file": "app.py",
              "line": 2179,
              "function": "load_student_credits"
            },
            {
              "file": "app.py",
              "line": 2486,
              "function": "_resolve_graduation_target_student"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/student/graduation/dashboard",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 2620,
          "function": "student_graduation_dashboard",
          "tables": [
            {
              "name": "student_credits",
              "file": "app.py",
              "line": 2182,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2454
                },
                {
                  "file": "init_db.py",
                  "line": 104
                }
              ]
            },
            {
              "name": "graduation_requirements",
              "file": "app.py",
              "line": 2532,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1738
                },
                {
                  "file": "init_db.py",
                  "line": 317
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2511,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "certificates",
              "file": "app.py",
              "line": 2512,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2512,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "certificates",
              "file": "app.py",
              "line": 2519,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2519,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2501,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "departments",
              "file": "app.py",
              "line": 2501,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 2620,
              "function": "student_graduation_dashboard"
            },
            {
              "file": "app.py",
              "line": 2609,
              "function": "_graduation_target_or_error"
            },
            {
              "file": "app.py",
              "line": 2538,
              "function": "_compute_graduation_dashboard"
            },
            {
              "file": "app.py",
              "line": 2173,
              "function": "load_course_map"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 2179,
              "function": "load_student_credits"
            },
            {
              "file": "app.py",
              "line": 2531,
              "function": "_load_dept_requirements"
            },
            {
              "file": "app.py",
              "line": 2509,
              "function": "_load_cohort"
            },
            {
              "file": "app.py",
              "line": 2206,
              "function": "summarize_credits"
            },
            {
              "file": "app.py",
              "line": 2500,
              "function": "_load_student_info"
            },
            {
              "file": "app.py",
              "line": 2486,
              "function": "_resolve_graduation_target_student"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/student/graduation/export.csv",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 2628,
          "function": "export_graduation_dashboard_csv",
          "tables": [
            {
              "name": "student_credits",
              "file": "app.py",
              "line": 2182,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2454
                },
                {
                  "file": "init_db.py",
                  "line": 104
                }
              ]
            },
            {
              "name": "graduation_requirements",
              "file": "app.py",
              "line": 2532,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1738
                },
                {
                  "file": "init_db.py",
                  "line": 317
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2511,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "certificates",
              "file": "app.py",
              "line": 2512,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2512,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "certificates",
              "file": "app.py",
              "line": 2519,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2519,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2501,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "departments",
              "file": "app.py",
              "line": 2501,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 2628,
              "function": "export_graduation_dashboard_csv"
            },
            {
              "file": "app.py",
              "line": 2609,
              "function": "_graduation_target_or_error"
            },
            {
              "file": "app.py",
              "line": 2538,
              "function": "_compute_graduation_dashboard"
            },
            {
              "file": "app.py",
              "line": 2173,
              "function": "load_course_map"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 2179,
              "function": "load_student_credits"
            },
            {
              "file": "app.py",
              "line": 2531,
              "function": "_load_dept_requirements"
            },
            {
              "file": "app.py",
              "line": 2509,
              "function": "_load_cohort"
            },
            {
              "file": "app.py",
              "line": 2206,
              "function": "summarize_credits"
            },
            {
              "file": "app.py",
              "line": 2500,
              "function": "_load_student_info"
            },
            {
              "file": "app.py",
              "line": 2486,
              "function": "_resolve_graduation_target_student"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/teacher/class-summary",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 2677,
          "function": "teacher_class_summary",
          "tables": [
            {
              "name": "student_credits",
              "file": "app.py",
              "line": 2182,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2454
                },
                {
                  "file": "init_db.py",
                  "line": 104
                }
              ]
            },
            {
              "name": "graduation_requirements",
              "file": "app.py",
              "line": 2532,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1738
                },
                {
                  "file": "init_db.py",
                  "line": 317
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2511,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "certificates",
              "file": "app.py",
              "line": 2512,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2512,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "certificates",
              "file": "app.py",
              "line": 2519,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2519,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2501,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "departments",
              "file": "app.py",
              "line": 2501,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2670,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 2677,
              "function": "teacher_class_summary"
            },
            {
              "file": "app.py",
              "line": 2538,
              "function": "_compute_graduation_dashboard"
            },
            {
              "file": "app.py",
              "line": 2173,
              "function": "load_course_map"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 2179,
              "function": "load_student_credits"
            },
            {
              "file": "app.py",
              "line": 2531,
              "function": "_load_dept_requirements"
            },
            {
              "file": "app.py",
              "line": 2509,
              "function": "_load_cohort"
            },
            {
              "file": "app.py",
              "line": 2206,
              "function": "summarize_credits"
            },
            {
              "file": "app.py",
              "line": 2500,
              "function": "_load_student_info"
            },
            {
              "file": "app.py",
              "line": 2669,
              "function": "_get_class_student_ids"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        }
      ],
      "frontend": [
        {
          "file": "static/index.html",
          "line": 1133
        },
        {
          "file": "static/index.html",
          "line": 3870
        },
        {
          "file": "static/index.html",
          "line": 4245
        },
        {
          "file": "static/index.html",
          "line": 4273
        },
        {
          "file": "static/index.html",
          "line": 4447
        },
        {
          "file": "static/index.html",
          "line": 4543
        }
      ]
    },
    {
      "id": "attendance",
      "name": "班級與個人出缺勤",
      "group": "導師班",
      "summary": "讀取出缺勤紀錄，依規則計算提醒並處理通知。",
      "routes": [
        {
          "url": "/api/teacher/class-attendance",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 2711,
          "function": "teacher_class_attendance",
          "tables": [
            {
              "name": "course_map",
              "file": "app.py",
              "line": 4463,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1358
                },
                {
                  "file": "init_db.py",
                  "line": 84
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 215,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 237,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "assignments",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 258
                },
                {
                  "file": "init_db.py",
                  "line": 546
                }
              ]
            },
            {
              "name": "assignment_submissions",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 287
                },
                {
                  "file": "init_db.py",
                  "line": 561
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 192,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 234,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 273,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 287,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 301,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 315,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 324,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 332,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 4450,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2704,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2670,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 120,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 129,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 140,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 97,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 136,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 2711,
              "function": "teacher_class_attendance"
            },
            {
              "file": "app.py",
              "line": 4457,
              "function": "current_attendance_semester"
            },
            {
              "file": "app.py",
              "line": 1262,
              "function": "current_academic_term"
            },
            {
              "file": "app.py",
              "line": 4462,
              "function": "course_semester_hours"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 4584,
              "function": "get_dashboard_source"
            },
            {
              "file": "dashboard/sources.py",
              "line": 63,
              "function": "PersonalScheduleSnapshotSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 178,
              "function": "MySQLDashboardSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 81,
              "function": "_fmt"
            },
            {
              "file": "app.py",
              "line": 4449,
              "function": "list_students"
            },
            {
              "file": "attendance/policy.py",
              "line": 39,
              "function": "summarize_attendance"
            },
            {
              "file": "attendance/policy.py",
              "line": 27,
              "function": "record_semester"
            },
            {
              "file": "attendance/policy.py",
              "line": 23,
              "function": "_round"
            },
            {
              "file": "attendance/policy.py",
              "line": 15,
              "function": "_number"
            },
            {
              "file": "app.py",
              "line": 2703,
              "function": "_list_class_names"
            },
            {
              "file": "app.py",
              "line": 2669,
              "function": "_get_class_student_ids"
            },
            {
              "file": "app.py",
              "line": 4444,
              "function": "get_attendance_source"
            },
            {
              "file": "attendance/sources.py",
              "line": 86,
              "function": "MySQLAttendanceSource"
            },
            {
              "file": "attendance/sources.py",
              "line": 43,
              "function": "_normalize"
            },
            {
              "file": "app.py",
              "line": 4453,
              "function": "course_weekly_hours"
            },
            {
              "file": "app.py",
              "line": 2173,
              "function": "load_course_map"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/student/attendance",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 4468,
          "function": "get_my_attendance",
          "tables": [
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 120,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 129,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 140,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 97,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 136,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "course_map",
              "file": "app.py",
              "line": 4463,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1358
                },
                {
                  "file": "init_db.py",
                  "line": 84
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 4468,
              "function": "get_my_attendance"
            },
            {
              "file": "app.py",
              "line": 4444,
              "function": "get_attendance_source"
            },
            {
              "file": "attendance/sources.py",
              "line": 86,
              "function": "MySQLAttendanceSource"
            },
            {
              "file": "attendance/sources.py",
              "line": 43,
              "function": "_normalize"
            },
            {
              "file": "app.py",
              "line": 4457,
              "function": "current_attendance_semester"
            },
            {
              "file": "app.py",
              "line": 1262,
              "function": "current_academic_term"
            },
            {
              "file": "app.py",
              "line": 4462,
              "function": "course_semester_hours"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 4453,
              "function": "course_weekly_hours"
            },
            {
              "file": "app.py",
              "line": 2173,
              "function": "load_course_map"
            },
            {
              "file": "attendance/policy.py",
              "line": 39,
              "function": "summarize_attendance"
            },
            {
              "file": "attendance/policy.py",
              "line": 27,
              "function": "record_semester"
            },
            {
              "file": "attendance/policy.py",
              "line": 23,
              "function": "_round"
            },
            {
              "file": "attendance/policy.py",
              "line": 15,
              "function": "_number"
            },
            {
              "file": "app.py",
              "line": 2190,
              "function": "current_student_id"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/attendance",
          "methods": [
            "GET",
            "POST"
          ],
          "file": "app.py",
          "line": 4485,
          "function": "manage_attendance_records",
          "tables": [
            {
              "name": "students",
              "file": "app.py",
              "line": 4450,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 120,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 129,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 140,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 97,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 136,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 4485,
              "function": "manage_attendance_records"
            },
            {
              "file": "app.py",
              "line": 4453,
              "function": "course_weekly_hours"
            },
            {
              "file": "app.py",
              "line": 2173,
              "function": "load_course_map"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "attendance/notify.py",
              "line": 73,
              "function": "get_mailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 32,
              "function": "ConsoleMailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 46,
              "function": "SmtpMailer"
            },
            {
              "file": "app.py",
              "line": 4449,
              "function": "list_students"
            },
            {
              "file": "app.py",
              "line": 4540,
              "function": "notify_new_absence"
            },
            {
              "file": "attendance/notify.py",
              "line": 27,
              "function": "campus_email"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 4444,
              "function": "get_attendance_source"
            },
            {
              "file": "attendance/sources.py",
              "line": 86,
              "function": "MySQLAttendanceSource"
            },
            {
              "file": "attendance/sources.py",
              "line": 43,
              "function": "_normalize"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/attendance/notify",
          "methods": [
            "POST"
          ],
          "file": "app.py",
          "line": 4557,
          "function": "notify_attendance_now",
          "tables": [
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 120,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 129,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 140,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 97,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 136,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 4557,
              "function": "notify_attendance_now"
            },
            {
              "file": "app.py",
              "line": 4444,
              "function": "get_attendance_source"
            },
            {
              "file": "attendance/sources.py",
              "line": 86,
              "function": "MySQLAttendanceSource"
            },
            {
              "file": "attendance/sources.py",
              "line": 43,
              "function": "_normalize"
            },
            {
              "file": "attendance/notify.py",
              "line": 88,
              "function": "send_pending_notifications"
            },
            {
              "file": "attendance/notify.py",
              "line": 27,
              "function": "campus_email"
            },
            {
              "file": "attendance/notify.py",
              "line": 73,
              "function": "get_mailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 32,
              "function": "ConsoleMailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 46,
              "function": "SmtpMailer"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        }
      ],
      "frontend": [
        {
          "file": "static/admin-core.html",
          "line": 3984
        },
        {
          "file": "static/admin-core.html",
          "line": 4027
        },
        {
          "file": "static/admin-core.html",
          "line": 4053
        },
        {
          "file": "static/admin.html",
          "line": 4828
        },
        {
          "file": "static/admin.html",
          "line": 4871
        },
        {
          "file": "static/admin.html",
          "line": 4897
        },
        {
          "file": "static/index.html",
          "line": 1504
        },
        {
          "file": "static/index.html",
          "line": 2841
        },
        {
          "file": "static/staff-admin.html",
          "line": 4074
        },
        {
          "file": "static/staff-admin.html",
          "line": 4117
        },
        {
          "file": "static/staff-admin.html",
          "line": 4143
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1930
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1024
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1038
        }
      ]
    },
    {
      "id": "class",
      "name": "我的導師班與學生總覽",
      "group": "導師班",
      "summary": "檢查導師班與學生授權，整合班級或學生的學習狀況。",
      "routes": [
        {
          "url": "/api/teacher/class-overview",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 2769,
          "function": "teacher_class_overview",
          "tables": [
            {
              "name": "student_credits",
              "file": "app.py",
              "line": 2182,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2454
                },
                {
                  "file": "init_db.py",
                  "line": 104
                }
              ]
            },
            {
              "name": "student_privacy_settings",
              "file": "app.py",
              "line": 3065,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3397
                },
                {
                  "file": "init_db.py",
                  "line": 303
                }
              ]
            },
            {
              "name": "course_map",
              "file": "app.py",
              "line": 4463,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1358
                },
                {
                  "file": "init_db.py",
                  "line": 84
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 4450,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2704,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 120,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 129,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 140,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 97,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 136,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2670,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 2769,
              "function": "teacher_class_overview"
            },
            {
              "file": "app.py",
              "line": 3149,
              "function": "compute_early_warning"
            },
            {
              "file": "app.py",
              "line": 2173,
              "function": "load_course_map"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 2206,
              "function": "summarize_credits"
            },
            {
              "file": "app.py",
              "line": 2179,
              "function": "load_student_credits"
            },
            {
              "file": "app.py",
              "line": 3062,
              "function": "load_privacy_settings"
            },
            {
              "file": "app.py",
              "line": 4457,
              "function": "current_attendance_semester"
            },
            {
              "file": "app.py",
              "line": 1262,
              "function": "current_academic_term"
            },
            {
              "file": "app.py",
              "line": 4462,
              "function": "course_semester_hours"
            },
            {
              "file": "app.py",
              "line": 4449,
              "function": "list_students"
            },
            {
              "file": "attendance/policy.py",
              "line": 39,
              "function": "summarize_attendance"
            },
            {
              "file": "attendance/policy.py",
              "line": 27,
              "function": "record_semester"
            },
            {
              "file": "attendance/policy.py",
              "line": 23,
              "function": "_round"
            },
            {
              "file": "attendance/policy.py",
              "line": 15,
              "function": "_number"
            },
            {
              "file": "app.py",
              "line": 2703,
              "function": "_list_class_names"
            },
            {
              "file": "app.py",
              "line": 4444,
              "function": "get_attendance_source"
            },
            {
              "file": "attendance/sources.py",
              "line": 86,
              "function": "MySQLAttendanceSource"
            },
            {
              "file": "attendance/sources.py",
              "line": 43,
              "function": "_normalize"
            },
            {
              "file": "app.py",
              "line": 4453,
              "function": "course_weekly_hours"
            },
            {
              "file": "app.py",
              "line": 2669,
              "function": "_get_class_student_ids"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/teacher/student-profile",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 2838,
          "function": "teacher_student_profile",
          "tables": [
            {
              "name": "students",
              "file": "app.py",
              "line": 2830,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 215,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 237,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "assignments",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 258
                },
                {
                  "file": "init_db.py",
                  "line": 546
                }
              ]
            },
            {
              "name": "assignment_submissions",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 287
                },
                {
                  "file": "init_db.py",
                  "line": 561
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 192,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 234,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 273,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 287,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 301,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 315,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 324,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 332,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 120,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 129,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 140,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 97,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "attendance/sources.py",
              "line": 136,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "student_credits",
              "file": "app.py",
              "line": 2182,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2454
                },
                {
                  "file": "init_db.py",
                  "line": 104
                }
              ]
            },
            {
              "name": "student_privacy_settings",
              "file": "app.py",
              "line": 3065,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3397
                },
                {
                  "file": "init_db.py",
                  "line": 303
                }
              ]
            },
            {
              "name": "course_map",
              "file": "app.py",
              "line": 4463,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1358
                },
                {
                  "file": "init_db.py",
                  "line": 84
                }
              ]
            },
            {
              "name": "graduation_requirements",
              "file": "app.py",
              "line": 2532,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1738
                },
                {
                  "file": "init_db.py",
                  "line": 317
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2511,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "certificates",
              "file": "app.py",
              "line": 2512,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2512,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "certificates",
              "file": "app.py",
              "line": 2519,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2519,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2501,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "departments",
              "file": "app.py",
              "line": 2501,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 2838,
              "function": "teacher_student_profile"
            },
            {
              "file": "app.py",
              "line": 2829,
              "function": "_student_parent_phone"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 4584,
              "function": "get_dashboard_source"
            },
            {
              "file": "dashboard/sources.py",
              "line": 63,
              "function": "PersonalScheduleSnapshotSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 178,
              "function": "MySQLDashboardSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 81,
              "function": "_fmt"
            },
            {
              "file": "app.py",
              "line": 4444,
              "function": "get_attendance_source"
            },
            {
              "file": "attendance/sources.py",
              "line": 86,
              "function": "MySQLAttendanceSource"
            },
            {
              "file": "attendance/sources.py",
              "line": 43,
              "function": "_normalize"
            },
            {
              "file": "app.py",
              "line": 3149,
              "function": "compute_early_warning"
            },
            {
              "file": "app.py",
              "line": 2173,
              "function": "load_course_map"
            },
            {
              "file": "app.py",
              "line": 2206,
              "function": "summarize_credits"
            },
            {
              "file": "app.py",
              "line": 2179,
              "function": "load_student_credits"
            },
            {
              "file": "app.py",
              "line": 3062,
              "function": "load_privacy_settings"
            },
            {
              "file": "app.py",
              "line": 4457,
              "function": "current_attendance_semester"
            },
            {
              "file": "app.py",
              "line": 1262,
              "function": "current_academic_term"
            },
            {
              "file": "app.py",
              "line": 4462,
              "function": "course_semester_hours"
            },
            {
              "file": "app.py",
              "line": 4453,
              "function": "course_weekly_hours"
            },
            {
              "file": "app.py",
              "line": 2538,
              "function": "_compute_graduation_dashboard"
            },
            {
              "file": "app.py",
              "line": 2531,
              "function": "_load_dept_requirements"
            },
            {
              "file": "app.py",
              "line": 2509,
              "function": "_load_cohort"
            },
            {
              "file": "app.py",
              "line": 2500,
              "function": "_load_student_info"
            },
            {
              "file": "attendance/policy.py",
              "line": 39,
              "function": "summarize_attendance"
            },
            {
              "file": "attendance/policy.py",
              "line": 27,
              "function": "record_semester"
            },
            {
              "file": "attendance/policy.py",
              "line": 23,
              "function": "_round"
            },
            {
              "file": "attendance/policy.py",
              "line": 15,
              "function": "_number"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        }
      ],
      "frontend": [
        {
          "file": "static/js/campus-features.js",
          "line": 1304
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1317
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1437
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1448
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1589
        }
      ]
    },
    {
      "id": "counseling",
      "name": "導生關懷紀錄",
      "group": "導師班",
      "summary": "檢查班級與紀錄權限，儲存晤談、追蹤進度並提供匯出。",
      "routes": [
        {
          "url": "/api/campus/counseling",
          "methods": [
            "GET"
          ],
          "file": "campus/counseling.py",
          "line": 204,
          "function": "list_counseling",
          "tables": [
            {
              "name": "counseling_records",
              "file": "campus/counseling.py",
              "line": 54,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1291
                },
                {
                  "file": "init_db.py",
                  "line": 997
                }
              ]
            },
            {
              "name": "counseling_records",
              "file": "campus/counseling.py",
              "line": 38,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1291
                },
                {
                  "file": "init_db.py",
                  "line": 997
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/counseling.py",
              "line": 204,
              "function": "list_counseling"
            },
            {
              "file": "campus/counseling.py",
              "line": 144,
              "function": "can_edit"
            },
            {
              "file": "campus/counseling.py",
              "line": 50,
              "function": "load_records"
            },
            {
              "file": "campus/counseling.py",
              "line": 41,
              "function": "_row"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/counseling.py",
              "line": 37,
              "function": "use_db"
            },
            {
              "file": "campus/counseling.py",
              "line": 121,
              "function": "scope_class"
            },
            {
              "file": "campus/counseling.py",
              "line": 117,
              "function": "class_names"
            }
          ],
          "storage": [
            "data/campus_store.json → counseling"
          ]
        },
        {
          "url": "/api/campus/counseling",
          "methods": [
            "POST"
          ],
          "file": "campus/counseling.py",
          "line": 234,
          "function": "create_counseling",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "counseling_records",
              "file": "campus/counseling.py",
              "line": 76,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1291
                },
                {
                  "file": "init_db.py",
                  "line": 997
                }
              ]
            },
            {
              "name": "counseling_records",
              "file": "campus/counseling.py",
              "line": 68,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1291
                },
                {
                  "file": "init_db.py",
                  "line": 997
                }
              ]
            },
            {
              "name": "counseling_records",
              "file": "campus/counseling.py",
              "line": 38,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1291
                },
                {
                  "file": "init_db.py",
                  "line": 997
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/counseling.py",
              "line": 234,
              "function": "create_counseling"
            },
            {
              "file": "campus/counseling.py",
              "line": 193,
              "function": "audit_summary"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/counseling.py",
              "line": 73,
              "function": "insert_record"
            },
            {
              "file": "campus/counseling.py",
              "line": 66,
              "function": "find_record"
            },
            {
              "file": "campus/counseling.py",
              "line": 41,
              "function": "_row"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "campus/counseling.py",
              "line": 37,
              "function": "use_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/counseling.py",
              "line": 148,
              "function": "clean"
            },
            {
              "file": "campus/counseling.py",
              "line": 132,
              "function": "student_in_scope"
            }
          ],
          "storage": [
            "data/campus_store.json → counseling"
          ]
        },
        {
          "url": "/api/campus/counseling/<int:record_id>",
          "methods": [
            "PUT",
            "DELETE"
          ],
          "file": "campus/counseling.py",
          "line": 256,
          "function": "edit_counseling",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "counseling_records",
              "file": "campus/counseling.py",
              "line": 105,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1291
                },
                {
                  "file": "init_db.py",
                  "line": 997
                }
              ]
            },
            {
              "name": "counseling_records",
              "file": "campus/counseling.py",
              "line": 38,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1291
                },
                {
                  "file": "init_db.py",
                  "line": 997
                }
              ]
            },
            {
              "name": "counseling_records",
              "file": "campus/counseling.py",
              "line": 94,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1291
                },
                {
                  "file": "init_db.py",
                  "line": 997
                }
              ]
            },
            {
              "name": "counseling_records",
              "file": "campus/counseling.py",
              "line": 68,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1291
                },
                {
                  "file": "init_db.py",
                  "line": 997
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/counseling.py",
              "line": 256,
              "function": "edit_counseling"
            },
            {
              "file": "campus/counseling.py",
              "line": 193,
              "function": "audit_summary"
            },
            {
              "file": "campus/counseling.py",
              "line": 132,
              "function": "student_in_scope"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/counseling.py",
              "line": 103,
              "function": "delete_record"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/counseling.py",
              "line": 37,
              "function": "use_db"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "campus/counseling.py",
              "line": 144,
              "function": "can_edit"
            },
            {
              "file": "campus/counseling.py",
              "line": 90,
              "function": "update_record"
            },
            {
              "file": "campus/counseling.py",
              "line": 41,
              "function": "_row"
            },
            {
              "file": "campus/counseling.py",
              "line": 66,
              "function": "find_record"
            },
            {
              "file": "campus/counseling.py",
              "line": 148,
              "function": "clean"
            }
          ],
          "storage": [
            "data/campus_store.json → counseling"
          ]
        },
        {
          "url": "/api/campus/counseling/mine",
          "methods": [
            "GET"
          ],
          "file": "campus/counseling.py",
          "line": 279,
          "function": "my_counseling_notices",
          "tables": [
            {
              "name": "counseling_records",
              "file": "campus/counseling.py",
              "line": 54,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1291
                },
                {
                  "file": "init_db.py",
                  "line": 997
                }
              ]
            },
            {
              "name": "counseling_records",
              "file": "campus/counseling.py",
              "line": 38,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1291
                },
                {
                  "file": "init_db.py",
                  "line": 997
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/counseling.py",
              "line": 279,
              "function": "my_counseling_notices"
            },
            {
              "file": "campus/counseling.py",
              "line": 50,
              "function": "load_records"
            },
            {
              "file": "campus/counseling.py",
              "line": 41,
              "function": "_row"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/counseling.py",
              "line": 37,
              "function": "use_db"
            }
          ],
          "storage": [
            "data/campus_store.json → counseling"
          ]
        },
        {
          "url": "/api/campus/counseling/export.csv",
          "methods": [
            "GET"
          ],
          "file": "campus/counseling.py",
          "line": 288,
          "function": "export_counseling",
          "tables": [
            {
              "name": "counseling_records",
              "file": "campus/counseling.py",
              "line": 54,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1291
                },
                {
                  "file": "init_db.py",
                  "line": 997
                }
              ]
            },
            {
              "name": "counseling_records",
              "file": "campus/counseling.py",
              "line": 38,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1291
                },
                {
                  "file": "init_db.py",
                  "line": 997
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/counseling.py",
              "line": 288,
              "function": "export_counseling"
            },
            {
              "file": "campus/counseling.py",
              "line": 50,
              "function": "load_records"
            },
            {
              "file": "campus/counseling.py",
              "line": 41,
              "function": "_row"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/counseling.py",
              "line": 37,
              "function": "use_db"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/counseling.py",
              "line": 121,
              "function": "scope_class"
            },
            {
              "file": "campus/counseling.py",
              "line": 117,
              "function": "class_names"
            }
          ],
          "storage": [
            "data/campus_store.json → counseling"
          ]
        }
      ],
      "frontend": [
        {
          "file": "static/index.html",
          "line": 2896
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1140
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1161
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1173
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1281
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1283
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1293
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1299
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1590
        }
      ]
    },
    {
      "id": "warning",
      "name": "學業預警",
      "group": "學習",
      "summary": "檢查查詢權限與授權，分析未通過科目和擋修風險。",
      "routes": [
        {
          "url": "/api/student/early-warning",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 3208,
          "function": "get_student_early_warning",
          "tables": [
            {
              "name": "student_credits",
              "file": "app.py",
              "line": 2182,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2454
                },
                {
                  "file": "init_db.py",
                  "line": 104
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2501,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "departments",
              "file": "app.py",
              "line": 2501,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            },
            {
              "name": "users",
              "file": "app.py",
              "line": 3144,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "student_privacy_settings",
              "file": "app.py",
              "line": 3065,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3397
                },
                {
                  "file": "init_db.py",
                  "line": 303
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 3208,
              "function": "get_student_early_warning"
            },
            {
              "file": "app.py",
              "line": 3149,
              "function": "compute_early_warning"
            },
            {
              "file": "app.py",
              "line": 2173,
              "function": "load_course_map"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 2206,
              "function": "summarize_credits"
            },
            {
              "file": "app.py",
              "line": 2179,
              "function": "load_student_credits"
            },
            {
              "file": "app.py",
              "line": 2500,
              "function": "_load_student_info"
            },
            {
              "file": "app.py",
              "line": 3142,
              "function": "find_class_advisor"
            },
            {
              "file": "app.py",
              "line": 3062,
              "function": "load_privacy_settings"
            }
          ],
          "storage": []
        }
      ],
      "frontend": [
        {
          "file": "static/index.html",
          "line": 4492
        },
        {
          "file": "static/index.html",
          "line": 4516
        },
        {
          "file": "static/index.html",
          "line": 4521
        }
      ]
    },
    {
      "id": "certs",
      "name": "證照與競賽成果",
      "group": "學習",
      "summary": "上傳成果並保存紀錄，由授權人員審核與統計。",
      "routes": [
        {
          "url": "/api/certificates",
          "methods": [
            "GET",
            "POST"
          ],
          "file": "app.py",
          "line": 4018,
          "function": "manage_certificates",
          "tables": [
            {
              "name": "certificates",
              "file": "app.py",
              "line": 4104,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "certificates",
              "file": "app.py",
              "line": 4046,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "certificates",
              "file": "app.py",
              "line": 4114,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2501,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "departments",
              "file": "app.py",
              "line": 2501,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 4018,
              "function": "manage_certificates"
            },
            {
              "file": "app.py",
              "line": 4005,
              "function": "teacher_can_view_student"
            },
            {
              "file": "app.py",
              "line": 2500,
              "function": "_load_student_info"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 4011,
              "function": "portfolio_row_dates"
            },
            {
              "file": "app.py",
              "line": 3666,
              "function": "_date_str"
            },
            {
              "file": "app.py",
              "line": 121,
              "function": "save_uploaded_file"
            },
            {
              "file": "app.py",
              "line": 118,
              "function": "allowed_file"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/certificates/<int:cert_id>",
          "methods": [
            "DELETE"
          ],
          "file": "app.py",
          "line": 4147,
          "function": "delete_certificate",
          "tables": [
            {
              "name": "certificates",
              "file": "app.py",
              "line": 4159,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "certificates",
              "file": "app.py",
              "line": 4167,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 4147,
              "function": "delete_certificate"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/competitions",
          "methods": [
            "GET",
            "POST"
          ],
          "file": "app.py",
          "line": 4191,
          "function": "manage_competitions",
          "tables": [
            {
              "name": "students",
              "file": "app.py",
              "line": 2501,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "departments",
              "file": "app.py",
              "line": 2501,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 4191,
              "function": "manage_competitions"
            },
            {
              "file": "app.py",
              "line": 4005,
              "function": "teacher_can_view_student"
            },
            {
              "file": "app.py",
              "line": 2500,
              "function": "_load_student_info"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 4011,
              "function": "portfolio_row_dates"
            },
            {
              "file": "app.py",
              "line": 3666,
              "function": "_date_str"
            },
            {
              "file": "app.py",
              "line": 121,
              "function": "save_uploaded_file"
            },
            {
              "file": "app.py",
              "line": 118,
              "function": "allowed_file"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/competitions/<int:comp_id>",
          "methods": [
            "DELETE"
          ],
          "file": "app.py",
          "line": 4294,
          "function": "delete_competition",
          "tables": [],
          "files": [
            {
              "file": "app.py",
              "line": 4294,
              "function": "delete_competition"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/certs/mine",
          "methods": [
            "GET"
          ],
          "file": "campus/certificates.py",
          "line": 214,
          "function": "my_certs",
          "tables": [
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 114,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/certificates.py",
              "line": 114,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 62,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 87,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/certificates.py",
              "line": 214,
              "function": "my_certs"
            },
            {
              "file": "campus/certificates.py",
              "line": 110,
              "function": "submissions"
            },
            {
              "file": "campus/certificates.py",
              "line": 68,
              "function": "_row_to_item"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/certificates.py",
              "line": 156,
              "function": "_json_submissions"
            },
            {
              "file": "campus/certificates.py",
              "line": 61,
              "function": "use_db"
            },
            {
              "file": "campus/certificates.py",
              "line": 96,
              "function": "_import_json_once"
            },
            {
              "file": "campus/certificates.py",
              "line": 85,
              "function": "_insert_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            }
          ],
          "storage": [
            "data/campus_store.json → cert_submissions"
          ]
        },
        {
          "url": "/api/campus/certs",
          "methods": [
            "POST"
          ],
          "file": "campus/certificates.py",
          "line": 223,
          "function": "create_cert",
          "tables": [
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 114,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/certificates.py",
              "line": 114,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 62,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 87,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/certificates.py",
              "line": 223,
              "function": "create_cert"
            },
            {
              "file": "app.py",
              "line": 121,
              "function": "save_uploaded_file"
            },
            {
              "file": "app.py",
              "line": 118,
              "function": "allowed_file"
            },
            {
              "file": "campus/certificates.py",
              "line": 120,
              "function": "add_submission"
            },
            {
              "file": "campus/certificates.py",
              "line": 110,
              "function": "submissions"
            },
            {
              "file": "campus/certificates.py",
              "line": 68,
              "function": "_row_to_item"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/certificates.py",
              "line": 156,
              "function": "_json_submissions"
            },
            {
              "file": "campus/certificates.py",
              "line": 61,
              "function": "use_db"
            },
            {
              "file": "campus/certificates.py",
              "line": 96,
              "function": "_import_json_once"
            },
            {
              "file": "campus/certificates.py",
              "line": 85,
              "function": "_insert_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            }
          ],
          "storage": [
            "data/campus_store.json → cert_submissions"
          ]
        },
        {
          "url": "/api/campus/certs/<int:item_id>",
          "methods": [
            "DELETE"
          ],
          "file": "campus/certificates.py",
          "line": 258,
          "function": "delete_cert",
          "tables": [
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 114,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/certificates.py",
              "line": 114,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 62,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 87,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 135,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/certificates.py",
              "line": 258,
              "function": "delete_cert"
            },
            {
              "file": "campus/certificates.py",
              "line": 110,
              "function": "submissions"
            },
            {
              "file": "campus/certificates.py",
              "line": 68,
              "function": "_row_to_item"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/certificates.py",
              "line": 156,
              "function": "_json_submissions"
            },
            {
              "file": "campus/certificates.py",
              "line": 61,
              "function": "use_db"
            },
            {
              "file": "campus/certificates.py",
              "line": 96,
              "function": "_import_json_once"
            },
            {
              "file": "campus/certificates.py",
              "line": 85,
              "function": "_insert_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/certificates.py",
              "line": 133,
              "function": "remove_submission"
            }
          ],
          "storage": [
            "data/campus_store.json → cert_submissions"
          ]
        },
        {
          "url": "/api/campus/certs/board",
          "methods": [
            "GET"
          ],
          "file": "campus/certificates.py",
          "line": 279,
          "function": "get_board",
          "tables": [],
          "files": [
            {
              "file": "campus/certificates.py",
              "line": 279,
              "function": "get_board"
            },
            {
              "file": "campus/certificates.py",
              "line": 273,
              "function": "board_layout"
            }
          ],
          "storage": [
            "data/campus_store.json → cert_board"
          ]
        },
        {
          "url": "/api/campus/certs/board",
          "methods": [
            "PUT"
          ],
          "file": "campus/certificates.py",
          "line": 286,
          "function": "save_board",
          "tables": [
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 114,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/certificates.py",
              "line": 114,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 62,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 87,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/certificates.py",
              "line": 286,
              "function": "save_board"
            },
            {
              "file": "campus/certificates.py",
              "line": 110,
              "function": "submissions"
            },
            {
              "file": "campus/certificates.py",
              "line": 68,
              "function": "_row_to_item"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/certificates.py",
              "line": 156,
              "function": "_json_submissions"
            },
            {
              "file": "campus/certificates.py",
              "line": 61,
              "function": "use_db"
            },
            {
              "file": "campus/certificates.py",
              "line": 96,
              "function": "_import_json_once"
            },
            {
              "file": "campus/certificates.py",
              "line": 85,
              "function": "_insert_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            }
          ],
          "storage": [
            "data/campus_store.json → cert_board",
            "data/campus_store.json → cert_submissions"
          ]
        },
        {
          "url": "/api/campus/certs/review",
          "methods": [
            "GET"
          ],
          "file": "campus/certificates.py",
          "line": 314,
          "function": "review_list",
          "tables": [
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 114,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/certificates.py",
              "line": 114,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 62,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 87,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/certificates.py",
              "line": 314,
              "function": "review_list"
            },
            {
              "file": "campus/certificates.py",
              "line": 203,
              "function": "can_review"
            },
            {
              "file": "campus/certificates.py",
              "line": 110,
              "function": "submissions"
            },
            {
              "file": "campus/certificates.py",
              "line": 68,
              "function": "_row_to_item"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/certificates.py",
              "line": 156,
              "function": "_json_submissions"
            },
            {
              "file": "campus/certificates.py",
              "line": 61,
              "function": "use_db"
            },
            {
              "file": "campus/certificates.py",
              "line": 96,
              "function": "_import_json_once"
            },
            {
              "file": "campus/certificates.py",
              "line": 85,
              "function": "_insert_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            }
          ],
          "storage": [
            "data/campus_store.json → cert_submissions"
          ]
        },
        {
          "url": "/api/campus/certs/<int:item_id>/review",
          "methods": [
            "POST"
          ],
          "file": "campus/certificates.py",
          "line": 327,
          "function": "review",
          "tables": [
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 114,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/certificates.py",
              "line": 114,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 62,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 87,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 146,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/certificates.py",
              "line": 327,
              "function": "review"
            },
            {
              "file": "campus/certificates.py",
              "line": 110,
              "function": "submissions"
            },
            {
              "file": "campus/certificates.py",
              "line": 68,
              "function": "_row_to_item"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/certificates.py",
              "line": 156,
              "function": "_json_submissions"
            },
            {
              "file": "campus/certificates.py",
              "line": 61,
              "function": "use_db"
            },
            {
              "file": "campus/certificates.py",
              "line": 96,
              "function": "_import_json_once"
            },
            {
              "file": "campus/certificates.py",
              "line": 85,
              "function": "_insert_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/certificates.py",
              "line": 203,
              "function": "can_review"
            },
            {
              "file": "campus/certificates.py",
              "line": 184,
              "function": "sync_to_graduation"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/certificates.py",
              "line": 143,
              "function": "save_review"
            }
          ],
          "storage": [
            "data/campus_store.json → cert_submissions"
          ]
        },
        {
          "url": "/api/campus/certs/exemption-reminder",
          "methods": [
            "GET"
          ],
          "file": "campus/certificates.py",
          "line": 354,
          "function": "exemption_reminder_route",
          "tables": [
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 114,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/certificates.py",
              "line": 114,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 62,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 87,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/certificates.py",
              "line": 354,
              "function": "exemption_reminder_route"
            },
            {
              "file": "campus/certificates.py",
              "line": 46,
              "function": "exemption_reminder"
            },
            {
              "file": "campus/certificates.py",
              "line": 110,
              "function": "submissions"
            },
            {
              "file": "campus/certificates.py",
              "line": 68,
              "function": "_row_to_item"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/certificates.py",
              "line": 156,
              "function": "_json_submissions"
            },
            {
              "file": "campus/certificates.py",
              "line": 61,
              "function": "use_db"
            },
            {
              "file": "campus/certificates.py",
              "line": 96,
              "function": "_import_json_once"
            },
            {
              "file": "campus/certificates.py",
              "line": 85,
              "function": "_insert_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            }
          ],
          "storage": [
            "data/campus_store.json → cert_submissions"
          ]
        },
        {
          "url": "/api/campus/certs/stats",
          "methods": [
            "GET"
          ],
          "file": "campus/certificates.py",
          "line": 361,
          "function": "stats",
          "tables": [
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 114,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/certificates.py",
              "line": 114,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 62,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            },
            {
              "name": "certificates",
              "file": "campus/certificates.py",
              "line": 87,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 675
                },
                {
                  "file": "init_db.py",
                  "line": 121
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/certificates.py",
              "line": 361,
              "function": "stats"
            },
            {
              "file": "campus/certificates.py",
              "line": 110,
              "function": "submissions"
            },
            {
              "file": "campus/certificates.py",
              "line": 68,
              "function": "_row_to_item"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/certificates.py",
              "line": 156,
              "function": "_json_submissions"
            },
            {
              "file": "campus/certificates.py",
              "line": 61,
              "function": "use_db"
            },
            {
              "file": "campus/certificates.py",
              "line": 96,
              "function": "_import_json_once"
            },
            {
              "file": "campus/certificates.py",
              "line": 85,
              "function": "_insert_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            }
          ],
          "storage": [
            "data/campus_store.json → cert_submissions"
          ]
        }
      ],
      "frontend": [
        {
          "file": "static/js/campus-features.js",
          "line": 584
        },
        {
          "file": "static/js/campus-features.js",
          "line": 626
        },
        {
          "file": "static/js/campus-features.js",
          "line": 646
        },
        {
          "file": "static/js/campus-features.js",
          "line": 720
        },
        {
          "file": "static/js/campus-features.js",
          "line": 737
        },
        {
          "file": "static/js/campus-features.js",
          "line": 857
        },
        {
          "file": "static/js/campus-features.js",
          "line": 918
        },
        {
          "file": "static/js/campus-features.js",
          "line": 944
        },
        {
          "file": "static/js/campus-features.js",
          "line": 954
        },
        {
          "file": "static/js/campus-shell.js",
          "line": 610
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 66
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 511
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 579
        }
      ]
    },
    {
      "id": "faculty",
      "name": "教師專長與我的課表",
      "group": "學習",
      "summary": "查詢教師專長、課表與辦公室資料，提供個人或管理端維護（含改班級、改教室即時同步）；教職員送出的老師名錄異動由管理員審核。",
      "routes": [
        {
          "url": "/api/campus/teachers",
          "methods": [
            "GET"
          ],
          "file": "campus/facilities.py",
          "line": 409,
          "function": "teachers",
          "tables": [
            {
              "name": "class_schedule",
              "file": "campus/facilities.py",
              "line": 200,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/facilities.py",
              "line": 409,
              "function": "teachers"
            },
            {
              "file": "campus/facilities.py",
              "line": 219,
              "function": "_norm_teacher_name"
            },
            {
              "file": "campus/facilities.py",
              "line": 384,
              "function": "teacher_status"
            },
            {
              "file": "campus/facilities.py",
              "line": 206,
              "function": "period_at"
            },
            {
              "file": "campus/facilities.py",
              "line": 174,
              "function": "load_buildings"
            },
            {
              "file": "campus/facilities.py",
              "line": 163,
              "function": "_map_config"
            },
            {
              "file": "campus/facilities.py",
              "line": 224,
              "function": "published_teachers"
            },
            {
              "file": "campus/facilities.py",
              "line": 199,
              "function": "load_schedule"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/facilities.py",
              "line": 145,
              "function": "parse_now"
            }
          ],
          "storage": [
            "data/campus_store.json → campus_map_config",
            "data/campus_store.json → class_schedule"
          ]
        },
        {
          "url": "/api/admin/teachers",
          "methods": [
            "GET"
          ],
          "file": "campus/teacher_admin.py",
          "line": 81,
          "function": "list_teachers",
          "tables": [],
          "files": [
            {
              "file": "campus/teacher_admin.py",
              "line": 81,
              "function": "list_teachers"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/teachers",
          "methods": [
            "POST"
          ],
          "file": "campus/teacher_admin.py",
          "line": 92,
          "function": "create_teacher",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/teacher_admin.py",
              "line": 92,
              "function": "create_teacher"
            },
            {
              "file": "campus/teacher_admin.py",
              "line": 74,
              "function": "_reviewer_meta"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/teacher_admin.py",
              "line": 65,
              "function": "_name_taken"
            },
            {
              "file": "campus/teacher_admin.py",
              "line": 23,
              "function": "_parse"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/teachers/<int:teacher_id>",
          "methods": [
            "PUT"
          ],
          "file": "campus/teacher_admin.py",
          "line": 113,
          "function": "update_teacher",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/teacher_admin.py",
              "line": 113,
              "function": "update_teacher"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/teacher_admin.py",
              "line": 65,
              "function": "_name_taken"
            },
            {
              "file": "campus/teacher_admin.py",
              "line": 23,
              "function": "_parse"
            },
            {
              "file": "campus/teacher_admin.py",
              "line": 61,
              "function": "_find"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/teachers/<int:teacher_id>",
          "methods": [
            "DELETE"
          ],
          "file": "campus/teacher_admin.py",
          "line": 143,
          "function": "delete_teacher",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/teacher_admin.py",
              "line": 143,
              "function": "delete_teacher"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/teacher_admin.py",
              "line": 61,
              "function": "_find"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/teachers/<int:teacher_id>/review",
          "methods": [
            "POST"
          ],
          "file": "campus/teacher_admin.py",
          "line": 162,
          "function": "review_teacher",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/teacher_admin.py",
              "line": 162,
              "function": "review_teacher"
            },
            {
              "file": "campus/teacher_admin.py",
              "line": 74,
              "function": "_reviewer_meta"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/teacher_admin.py",
              "line": 61,
              "function": "_find"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/teachers/photo",
          "methods": [
            "POST"
          ],
          "file": "campus/teacher_admin.py",
          "line": 197,
          "function": "upload_photo",
          "tables": [],
          "files": [
            {
              "file": "campus/teacher_admin.py",
              "line": 197,
              "function": "upload_photo"
            },
            {
              "file": "app.py",
              "line": 121,
              "function": "save_uploaded_file"
            },
            {
              "file": "app.py",
              "line": 118,
              "function": "allowed_file"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/schedules",
          "methods": [
            "GET"
          ],
          "file": "campus/teacher_admin.py",
          "line": 274,
          "function": "admin_list_schedules",
          "tables": [],
          "files": [
            {
              "file": "campus/teacher_admin.py",
              "line": 274,
              "function": "admin_list_schedules"
            },
            {
              "file": "campus/teacher_admin.py",
              "line": 224,
              "function": "_deny_dorm_only_schedule"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/schedules",
          "methods": [
            "POST"
          ],
          "file": "campus/teacher_admin.py",
          "line": 306,
          "function": "admin_create_schedule",
          "tables": [
            {
              "name": "class_schedule",
              "file": "campus/teacher_admin.py",
              "line": 316,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "campus/teacher_admin.py",
              "line": 269,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/teacher_admin.py",
              "line": 306,
              "function": "admin_create_schedule"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/teacher_admin.py",
              "line": 268,
              "function": "_schedule_using_db"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "campus/teacher_admin.py",
              "line": 231,
              "function": "_parse_schedule_payload"
            },
            {
              "file": "campus/teacher_admin.py",
              "line": 224,
              "function": "_deny_dorm_only_schedule"
            }
          ],
          "storage": [
            "data/campus_store.json → class_schedule"
          ]
        },
        {
          "url": "/api/admin/schedules/<int:schedule_id>",
          "methods": [
            "PUT"
          ],
          "file": "campus/teacher_admin.py",
          "line": 337,
          "function": "admin_update_schedule",
          "tables": [
            {
              "name": "class_schedule",
              "file": "campus/teacher_admin.py",
              "line": 353,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "campus/teacher_admin.py",
              "line": 344,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "campus/teacher_admin.py",
              "line": 269,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/teacher_admin.py",
              "line": 337,
              "function": "admin_update_schedule"
            },
            {
              "file": "campus/teacher_admin.py",
              "line": 231,
              "function": "_parse_schedule_payload"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/teacher_admin.py",
              "line": 268,
              "function": "_schedule_using_db"
            },
            {
              "file": "campus/teacher_admin.py",
              "line": 224,
              "function": "_deny_dorm_only_schedule"
            }
          ],
          "storage": [
            "data/campus_store.json → class_schedule"
          ]
        },
        {
          "url": "/api/admin/schedules/<int:schedule_id>",
          "methods": [
            "DELETE"
          ],
          "file": "campus/teacher_admin.py",
          "line": 383,
          "function": "admin_delete_schedule",
          "tables": [
            {
              "name": "class_schedule",
              "file": "campus/teacher_admin.py",
              "line": 389,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "campus/teacher_admin.py",
              "line": 393,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "campus/teacher_admin.py",
              "line": 269,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/teacher_admin.py",
              "line": 383,
              "function": "admin_delete_schedule"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/teacher_admin.py",
              "line": 268,
              "function": "_schedule_using_db"
            },
            {
              "file": "campus/teacher_admin.py",
              "line": 224,
              "function": "_deny_dorm_only_schedule"
            }
          ],
          "storage": [
            "data/campus_store.json → class_schedule"
          ]
        },
        {
          "url": "/api/faculty",
          "methods": [
            "GET"
          ],
          "file": "faculty/__init__.py",
          "line": 231,
          "function": "search_faculty",
          "tables": [
            {
              "name": "faculty_profiles",
              "file": "faculty/__init__.py",
              "line": 189,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1666
                },
                {
                  "file": "init_db.py",
                  "line": 698
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "campus/facilities.py",
              "line": 200,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            }
          ],
          "files": [
            {
              "file": "faculty/__init__.py",
              "line": 231,
              "function": "search_faculty"
            },
            {
              "file": "faculty/__init__.py",
              "line": 224,
              "function": "_teacher_name"
            },
            {
              "file": "faculty/__init__.py",
              "line": 202,
              "function": "_decorate"
            },
            {
              "file": "faculty/__init__.py",
              "line": 197,
              "function": "_norm_name"
            },
            {
              "file": "campus/facilities.py",
              "line": 174,
              "function": "load_buildings"
            },
            {
              "file": "campus/facilities.py",
              "line": 163,
              "function": "_map_config"
            },
            {
              "file": "campus/facilities.py",
              "line": 384,
              "function": "teacher_status"
            },
            {
              "file": "campus/facilities.py",
              "line": 219,
              "function": "_norm_teacher_name"
            },
            {
              "file": "campus/facilities.py",
              "line": 206,
              "function": "period_at"
            },
            {
              "file": "faculty/__init__.py",
              "line": 188,
              "function": "load_profiles"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/facilities.py",
              "line": 224,
              "function": "published_teachers"
            },
            {
              "file": "campus/facilities.py",
              "line": 199,
              "function": "load_schedule"
            }
          ],
          "storage": [
            "data/campus_store.json → campus_map_config",
            "data/campus_store.json → class_schedule"
          ]
        },
        {
          "url": "/api/faculty/me",
          "methods": [
            "GET",
            "PUT"
          ],
          "file": "faculty/__init__.py",
          "line": 334,
          "function": "my_profile",
          "tables": [
            {
              "name": "faculty_profiles",
              "file": "faculty/__init__.py",
              "line": 189,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1666
                },
                {
                  "file": "init_db.py",
                  "line": 698
                }
              ]
            },
            {
              "name": "faculty_profiles",
              "file": "faculty/__init__.py",
              "line": 327,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1666
                },
                {
                  "file": "init_db.py",
                  "line": 698
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "faculty/__init__.py",
              "line": 334,
              "function": "my_profile"
            },
            {
              "file": "faculty/__init__.py",
              "line": 188,
              "function": "load_profiles"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "faculty/__init__.py",
              "line": 184,
              "function": "_error"
            },
            {
              "file": "faculty/__init__.py",
              "line": 325,
              "function": "_save"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "faculty/__init__.py",
              "line": 287,
              "function": "_parse_profile"
            },
            {
              "file": "faculty/__init__.py",
              "line": 224,
              "function": "_teacher_name"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/faculty",
          "methods": [
            "GET",
            "POST"
          ],
          "file": "faculty/__init__.py",
          "line": 363,
          "function": "admin_faculty",
          "tables": [
            {
              "name": "faculty_profiles",
              "file": "faculty/__init__.py",
              "line": 378,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1666
                },
                {
                  "file": "init_db.py",
                  "line": 698
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "campus/facilities.py",
              "line": 200,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "faculty_profiles",
              "file": "faculty/__init__.py",
              "line": 189,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1666
                },
                {
                  "file": "init_db.py",
                  "line": 698
                }
              ]
            }
          ],
          "files": [
            {
              "file": "faculty/__init__.py",
              "line": 363,
              "function": "admin_faculty"
            },
            {
              "file": "campus/facilities.py",
              "line": 224,
              "function": "published_teachers"
            },
            {
              "file": "campus/facilities.py",
              "line": 199,
              "function": "load_schedule"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/facilities.py",
              "line": 219,
              "function": "_norm_teacher_name"
            },
            {
              "file": "faculty/__init__.py",
              "line": 184,
              "function": "_error"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "faculty/__init__.py",
              "line": 287,
              "function": "_parse_profile"
            },
            {
              "file": "faculty/__init__.py",
              "line": 188,
              "function": "load_profiles"
            },
            {
              "file": "faculty/__init__.py",
              "line": 354,
              "function": "_require_admin"
            }
          ],
          "storage": [
            "data/campus_store.json → class_schedule"
          ]
        },
        {
          "url": "/api/admin/faculty/<int:profile_id>",
          "methods": [
            "PUT",
            "DELETE"
          ],
          "file": "faculty/__init__.py",
          "line": 390,
          "function": "admin_faculty_item",
          "tables": [
            {
              "name": "faculty_profiles",
              "file": "faculty/__init__.py",
              "line": 400,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1666
                },
                {
                  "file": "init_db.py",
                  "line": 698
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "faculty_profiles",
              "file": "faculty/__init__.py",
              "line": 327,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1666
                },
                {
                  "file": "init_db.py",
                  "line": 698
                }
              ]
            },
            {
              "name": "faculty_profiles",
              "file": "faculty/__init__.py",
              "line": 189,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1666
                },
                {
                  "file": "init_db.py",
                  "line": 698
                }
              ]
            }
          ],
          "files": [
            {
              "file": "faculty/__init__.py",
              "line": 390,
              "function": "admin_faculty_item"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "faculty/__init__.py",
              "line": 184,
              "function": "_error"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "faculty/__init__.py",
              "line": 325,
              "function": "_save"
            },
            {
              "file": "faculty/__init__.py",
              "line": 287,
              "function": "_parse_profile"
            },
            {
              "file": "faculty/__init__.py",
              "line": 188,
              "function": "load_profiles"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "faculty/__init__.py",
              "line": 354,
              "function": "_require_admin"
            }
          ],
          "storage": []
        }
      ],
      "frontend": [
        {
          "file": "static/admin-core.html",
          "line": 3126
        },
        {
          "file": "static/admin-core.html",
          "line": 3192
        },
        {
          "file": "static/admin-core.html",
          "line": 3203
        },
        {
          "file": "static/admin.html",
          "line": 3902
        },
        {
          "file": "static/admin.html",
          "line": 3968
        },
        {
          "file": "static/admin.html",
          "line": 3979
        },
        {
          "file": "static/staff-admin.html",
          "line": 3364
        },
        {
          "file": "static/staff-admin.html",
          "line": 3430
        },
        {
          "file": "static/staff-admin.html",
          "line": 3441
        },
        {
          "file": "static/js/admin-core.js",
          "line": 2457
        },
        {
          "file": "static/js/admin-core.js",
          "line": 2505
        },
        {
          "file": "static/js/admin-core.js",
          "line": 2695
        },
        {
          "file": "static/js/admin-core.js",
          "line": 2806
        },
        {
          "file": "static/js/admin-core.js",
          "line": 2821
        },
        {
          "file": "static/js/admin-core.js",
          "line": 2840
        },
        {
          "file": "static/js/admin-core.js",
          "line": 2942
        },
        {
          "file": "static/js/admin-core.js",
          "line": 2956
        },
        {
          "file": "static/js/campus-features.js",
          "line": 977
        },
        {
          "file": "static/js/campus-features.js",
          "line": 983
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1587
        },
        {
          "file": "static/js/campus-life.js",
          "line": 776
        },
        {
          "file": "static/js/campus-life.js",
          "line": 781
        },
        {
          "file": "static/js/faculty.js",
          "line": 84
        },
        {
          "file": "static/js/faculty.js",
          "line": 94
        },
        {
          "file": "static/js/faculty.js",
          "line": 241
        },
        {
          "file": "static/js/faculty.js",
          "line": 265
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 1025
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 1101
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 1118
        }
      ]
    },
    {
      "id": "assistant",
      "name": "智慧搜尋與校規瀏覽",
      "group": "校務",
      "summary": "比對申請流程與規章，依設定產生問題回覆；也可直接瀏覽全部分類與申辦流程。",
      "routes": [
        {
          "url": "/api/assistant/ask",
          "methods": [
            "POST"
          ],
          "file": "assistant/__init__.py",
          "line": 153,
          "function": "ask",
          "tables": [
            {
              "name": "unmatched_queries",
              "file": "app.py",
              "line": 1761,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3721
                },
                {
                  "file": "init_db.py",
                  "line": 273
                }
              ]
            },
            {
              "name": "synonym_dictionary",
              "file": "app.py",
              "line": 3405,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            },
            {
              "name": "knowledge_base",
              "file": "app.py",
              "line": 3469,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1765
                },
                {
                  "file": "init_db.py",
                  "line": 181
                }
              ]
            },
            {
              "name": "knowledge_categories",
              "file": "app.py",
              "line": 3469,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1795
                },
                {
                  "file": "init_db.py",
                  "line": 152
                }
              ]
            },
            {
              "name": "checklist_items",
              "file": "app.py",
              "line": 2944,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 929
                },
                {
                  "file": "init_db.py",
                  "line": 213
                }
              ]
            },
            {
              "name": "search_logs",
              "file": "app.py",
              "line": 1712,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2308
                },
                {
                  "file": "init_db.py",
                  "line": 442
                }
              ]
            }
          ],
          "files": [
            {
              "file": "assistant/__init__.py",
              "line": 153,
              "function": "ask"
            },
            {
              "file": "assistant/__init__.py",
              "line": 145,
              "function": "_rule_payload"
            },
            {
              "file": "assistant/__init__.py",
              "line": 139,
              "function": "_flow_payload"
            },
            {
              "file": "assistant/__init__.py",
              "line": 96,
              "function": "ask_claude"
            },
            {
              "file": "assistant/__init__.py",
              "line": 81,
              "function": "_context_text"
            },
            {
              "file": "assistant/__init__.py",
              "line": 72,
              "function": "_get_client"
            },
            {
              "file": "assistant/__init__.py",
              "line": 62,
              "function": "claude_enabled"
            },
            {
              "file": "app.py",
              "line": 1757,
              "function": "record_unmatched_query"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 3403,
              "function": "load_synonyms"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 3466,
              "function": "load_rules"
            },
            {
              "file": "app.py",
              "line": 2942,
              "function": "load_checklists"
            },
            {
              "file": "assistant/__init__.py",
              "line": 127,
              "function": "_too_many"
            },
            {
              "file": "app.py",
              "line": 1706,
              "function": "log_search"
            },
            {
              "file": "assistant/__init__.py",
              "line": 26,
              "function": "find_places"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/assistant/status",
          "methods": [
            "GET"
          ],
          "file": "assistant/__init__.py",
          "line": 205,
          "function": "status",
          "tables": [],
          "files": [
            {
              "file": "assistant/__init__.py",
              "line": 205,
              "function": "status"
            },
            {
              "file": "assistant/__init__.py",
              "line": 62,
              "function": "claude_enabled"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/rules/tree",
          "methods": [
            "GET"
          ],
          "file": "campus/rules_ext.py",
          "line": 38,
          "function": "tree",
          "tables": [
            {
              "name": "knowledge_base",
              "file": "campus/rules_ext.py",
              "line": 12,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1765
                },
                {
                  "file": "init_db.py",
                  "line": 181
                }
              ]
            },
            {
              "name": "knowledge_categories",
              "file": "campus/rules_ext.py",
              "line": 12,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1795
                },
                {
                  "file": "init_db.py",
                  "line": 152
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/rules_ext.py",
              "line": 38,
              "function": "tree"
            },
            {
              "file": "campus/rules_ext.py",
              "line": 21,
              "function": "rule_card"
            },
            {
              "file": "campus/rules_ext.py",
              "line": 16,
              "function": "related_checklist"
            },
            {
              "file": "campus/rules_ext.py",
              "line": 10,
              "function": "load_kb"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            }
          ],
          "storage": []
        }
      ],
      "frontend": [
        {
          "file": "static/js/assistant.js",
          "line": 21
        },
        {
          "file": "static/js/assistant.js",
          "line": 57
        },
        {
          "file": "static/js/assistant.js",
          "line": 67
        },
        {
          "file": "static/js/assistant.js",
          "line": 125
        },
        {
          "file": "static/js/assistant.js",
          "line": 159
        }
      ]
    },
    {
      "id": "checklist",
      "name": "行政申請流程",
      "group": "校務",
      "summary": "讀取申請步驟與應備文件，保存個人的勾選進度；表單可隨時查詢並加入常用。",
      "routes": [
        {
          "url": "/api/checklist/progress",
          "methods": [
            "GET",
            "POST"
          ],
          "file": "app.py",
          "line": 2989,
          "function": "manage_checklist_progress",
          "tables": [
            {
              "name": "checklist_progress",
              "file": "app.py",
              "line": 2956,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 964
                },
                {
                  "file": "init_db.py",
                  "line": 455
                }
              ]
            },
            {
              "name": "checklist_items",
              "file": "app.py",
              "line": 2944,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 929
                },
                {
                  "file": "init_db.py",
                  "line": 213
                }
              ]
            },
            {
              "name": "checklist_progress",
              "file": "app.py",
              "line": 2971,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 964
                },
                {
                  "file": "init_db.py",
                  "line": 455
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 2989,
              "function": "manage_checklist_progress"
            },
            {
              "file": "app.py",
              "line": 2953,
              "function": "load_checklist_progress"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 2942,
              "function": "load_checklists"
            },
            {
              "file": "app.py",
              "line": 2966,
              "function": "save_checklist_step"
            },
            {
              "file": "app.py",
              "line": 2190,
              "function": "current_student_id"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/student/my-applications",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 3024,
          "function": "get_my_applications",
          "tables": [
            {
              "name": "checklist_items",
              "file": "app.py",
              "line": 2944,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 929
                },
                {
                  "file": "init_db.py",
                  "line": 213
                }
              ]
            },
            {
              "name": "checklist_progress",
              "file": "app.py",
              "line": 2956,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 964
                },
                {
                  "file": "init_db.py",
                  "line": 455
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 3024,
              "function": "get_my_applications"
            },
            {
              "file": "app.py",
              "line": 2942,
              "function": "load_checklists"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 2953,
              "function": "load_checklist_progress"
            },
            {
              "file": "app.py",
              "line": 2190,
              "function": "current_student_id"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/checklists",
          "methods": [
            "GET",
            "POST"
          ],
          "file": "app.py",
          "line": 3276,
          "function": "manage_checklists",
          "tables": [
            {
              "name": "checklist_items",
              "file": "app.py",
              "line": 3309,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 929
                },
                {
                  "file": "init_db.py",
                  "line": 213
                }
              ]
            },
            {
              "name": "checklist_items",
              "file": "app.py",
              "line": 2944,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 929
                },
                {
                  "file": "init_db.py",
                  "line": 213
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 3276,
              "function": "manage_checklists"
            },
            {
              "file": "app.py",
              "line": 2942,
              "function": "load_checklists"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 296,
              "function": "write_roles_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/checklists/<int:item_id>",
          "methods": [
            "PUT",
            "DELETE"
          ],
          "file": "app.py",
          "line": 3329,
          "function": "update_or_delete_checklist",
          "tables": [
            {
              "name": "checklist_items",
              "file": "app.py",
              "line": 3331,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 929
                },
                {
                  "file": "init_db.py",
                  "line": 213
                }
              ]
            },
            {
              "name": "checklist_items",
              "file": "app.py",
              "line": 3386,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 929
                },
                {
                  "file": "init_db.py",
                  "line": 213
                }
              ]
            },
            {
              "name": "checklist_items",
              "file": "app.py",
              "line": 3344,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 929
                },
                {
                  "file": "init_db.py",
                  "line": 213
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 3329,
              "function": "update_or_delete_checklist"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/forms",
          "methods": [
            "GET"
          ],
          "file": "campus/services.py",
          "line": 177,
          "function": "forms_list",
          "tables": [
            {
              "name": "user_preferences",
              "file": "campus/services.py",
              "line": 169,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3878
                },
                {
                  "file": "init_db.py",
                  "line": 683
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/services.py",
              "line": 177,
              "function": "forms_list"
            },
            {
              "file": "campus/services.py",
              "line": 158,
              "function": "_form_matches"
            },
            {
              "file": "campus/services.py",
              "line": 130,
              "function": "_all_forms"
            },
            {
              "file": "campus/services.py",
              "line": 166,
              "function": "_favorite_forms"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/forms/favorites",
          "methods": [
            "PUT"
          ],
          "file": "campus/services.py",
          "line": 189,
          "function": "forms_favorites",
          "tables": [
            {
              "name": "user_preferences",
              "file": "campus/services.py",
              "line": 203,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3878
                },
                {
                  "file": "init_db.py",
                  "line": 683
                }
              ]
            },
            {
              "name": "user_preferences",
              "file": "campus/services.py",
              "line": 169,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3878
                },
                {
                  "file": "init_db.py",
                  "line": 683
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/services.py",
              "line": 189,
              "function": "forms_favorites"
            },
            {
              "file": "campus/services.py",
              "line": 130,
              "function": "_all_forms"
            },
            {
              "file": "campus/services.py",
              "line": 166,
              "function": "_favorite_forms"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            }
          ],
          "storage": [
            "data/campus_store.json → favorite_forms"
          ]
        },
        {
          "url": "/api/campus/checklist-docs",
          "methods": [
            "GET",
            "POST"
          ],
          "file": "campus/services.py",
          "line": 219,
          "function": "checklist_docs",
          "tables": [],
          "files": [
            {
              "file": "campus/services.py",
              "line": 219,
              "function": "checklist_docs"
            }
          ],
          "storage": [
            "data/campus_store.json → checklist_docs"
          ]
        }
      ],
      "frontend": [
        {
          "file": "static/admin-core.html",
          "line": 2930
        },
        {
          "file": "static/admin.html",
          "line": 3567
        },
        {
          "file": "static/admin.html",
          "line": 3651
        },
        {
          "file": "static/admin.html",
          "line": 3664
        },
        {
          "file": "static/index.html",
          "line": 1077
        },
        {
          "file": "static/index.html",
          "line": 4037
        },
        {
          "file": "static/index.html",
          "line": 4041
        },
        {
          "file": "static/index.html",
          "line": 4043
        },
        {
          "file": "static/index.html",
          "line": 4143
        },
        {
          "file": "static/index.html",
          "line": 4181
        },
        {
          "file": "static/staff-admin.html",
          "line": 3029
        },
        {
          "file": "static/staff-admin.html",
          "line": 3113
        },
        {
          "file": "static/staff-admin.html",
          "line": 3126
        },
        {
          "file": "static/js/campus-features.js",
          "line": 251
        },
        {
          "file": "static/js/campus-features.js",
          "line": 270
        },
        {
          "file": "static/js/forms-finder.js",
          "line": 25
        },
        {
          "file": "static/js/forms-finder.js",
          "line": 30
        },
        {
          "file": "static/js/forms-finder.js",
          "line": 67
        }
      ]
    },
    {
      "id": "calendar",
      "name": "行事曆與期限提醒",
      "group": "校務",
      "summary": "整合校曆、申辦期限與個人行程，依日期回傳事件。",
      "routes": [
        {
          "url": "/api/calendar/current-week",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 1318,
          "function": "get_current_week",
          "tables": [],
          "files": [
            {
              "file": "app.py",
              "line": 1318,
              "function": "get_current_week"
            },
            {
              "file": "app.py",
              "line": 1290,
              "function": "calendar_highlights"
            },
            {
              "file": "app.py",
              "line": 1262,
              "function": "current_academic_term"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/deadlines",
          "methods": [
            "GET",
            "POST"
          ],
          "file": "app.py",
          "line": 1394,
          "function": "manage_deadlines",
          "tables": [
            {
              "name": "deadlines",
              "file": "app.py",
              "line": 1402,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1499
                },
                {
                  "file": "init_db.py",
                  "line": 377
                }
              ]
            },
            {
              "name": "deadlines",
              "file": "app.py",
              "line": 1442,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1499
                },
                {
                  "file": "init_db.py",
                  "line": 377
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 1394,
              "function": "manage_deadlines"
            },
            {
              "file": "app.py",
              "line": 1346,
              "function": "_compute_deadline_status"
            },
            {
              "file": "app.py",
              "line": 1336,
              "function": "_deadline_visible_to_role"
            },
            {
              "file": "app.py",
              "line": 1384,
              "function": "normalize_deadline_row"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 296,
              "function": "write_roles_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/deadlines/<int:deadline_id>",
          "methods": [
            "PUT",
            "DELETE"
          ],
          "file": "app.py",
          "line": 1459,
          "function": "update_or_delete_deadline",
          "tables": [
            {
              "name": "deadlines",
              "file": "app.py",
              "line": 1461,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1499
                },
                {
                  "file": "init_db.py",
                  "line": 377
                }
              ]
            },
            {
              "name": "deadlines",
              "file": "app.py",
              "line": 1513,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1499
                },
                {
                  "file": "init_db.py",
                  "line": 377
                }
              ]
            },
            {
              "name": "deadlines",
              "file": "app.py",
              "line": 1474,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1499
                },
                {
                  "file": "init_db.py",
                  "line": 377
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 1459,
              "function": "update_or_delete_deadline"
            },
            {
              "file": "app.py",
              "line": 1346,
              "function": "_compute_deadline_status"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 1384,
              "function": "normalize_deadline_row"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/calendar/now",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 1588,
          "function": "get_calendar_now",
          "tables": [
            {
              "name": "academic_calendar",
              "file": "app.py",
              "line": 1545,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            },
            {
              "name": "academic_calendar",
              "file": "app.py",
              "line": 1549,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 1588,
              "function": "get_calendar_now"
            },
            {
              "file": "app.py",
              "line": 1538,
              "function": "fetch_calendar_events"
            },
            {
              "file": "app.py",
              "line": 1530,
              "function": "normalize_calendar_row"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/academic-calendar",
          "methods": [
            "GET",
            "POST"
          ],
          "file": "app.py",
          "line": 1616,
          "function": "manage_academic_calendar",
          "tables": [
            {
              "name": "academic_calendar",
              "file": "app.py",
              "line": 1629,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            },
            {
              "name": "academic_calendar",
              "file": "app.py",
              "line": 1545,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            },
            {
              "name": "academic_calendar",
              "file": "app.py",
              "line": 1549,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 1616,
              "function": "manage_academic_calendar"
            },
            {
              "file": "app.py",
              "line": 1538,
              "function": "fetch_calendar_events"
            },
            {
              "file": "app.py",
              "line": 1530,
              "function": "normalize_calendar_row"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 1558,
              "function": "parse_calendar_payload"
            },
            {
              "file": "app.py",
              "line": 296,
              "function": "write_roles_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/academic-calendar/<int:event_id>",
          "methods": [
            "PUT",
            "DELETE"
          ],
          "file": "app.py",
          "line": 1649,
          "function": "update_or_delete_academic_calendar",
          "tables": [
            {
              "name": "academic_calendar",
              "file": "app.py",
              "line": 1660,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            },
            {
              "name": "academic_calendar",
              "file": "app.py",
              "line": 1674,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            },
            {
              "name": "academic_calendar",
              "file": "app.py",
              "line": 1666,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            },
            {
              "name": "academic_calendar",
              "file": "app.py",
              "line": 1669,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 1649,
              "function": "update_or_delete_academic_calendar"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 1530,
              "function": "normalize_calendar_row"
            },
            {
              "file": "app.py",
              "line": 1558,
              "function": "parse_calendar_payload"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/school-calendar",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 4364,
          "function": "get_school_calendar",
          "tables": [
            {
              "name": "checklist_items",
              "file": "app.py",
              "line": 2944,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 929
                },
                {
                  "file": "init_db.py",
                  "line": 213
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 4364,
              "function": "get_school_calendar"
            },
            {
              "file": "app.py",
              "line": 3572,
              "function": "load_quick_links"
            },
            {
              "file": "app.py",
              "line": 4336,
              "function": "_calendar_event_detail"
            },
            {
              "file": "school_calendar/actions.py",
              "line": 44,
              "function": "match_actions"
            },
            {
              "file": "app.py",
              "line": 2942,
              "function": "load_checklists"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/school-calendar/sync",
          "methods": [
            "POST"
          ],
          "file": "app.py",
          "line": 4387,
          "function": "sync_school_calendar",
          "tables": [],
          "files": [
            {
              "file": "app.py",
              "line": 4387,
              "function": "sync_school_calendar"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/calendar/sync",
          "methods": [
            "POST"
          ],
          "file": "campus/calendar_ext.py",
          "line": 180,
          "function": "sync_ukn_calendar",
          "tables": [],
          "files": [
            {
              "file": "campus/calendar_ext.py",
              "line": 180,
              "function": "sync_ukn_calendar"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 127,
              "function": "_fetch_and_store_ukn_calendar"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 119,
              "function": "guess_category"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 79,
              "function": "parse_ics"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/calendar/month",
          "methods": [
            "GET"
          ],
          "file": "campus/calendar_ext.py",
          "line": 421,
          "function": "calendar_month",
          "tables": [
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 215,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 237,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "assignments",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 258
                },
                {
                  "file": "init_db.py",
                  "line": 546
                }
              ]
            },
            {
              "name": "assignment_submissions",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 287
                },
                {
                  "file": "init_db.py",
                  "line": 561
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 192,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 234,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 273,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 287,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 301,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 315,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 324,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 332,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "academic_calendar",
              "file": "campus/calendar_ext.py",
              "line": 290,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            },
            {
              "name": "academic_calendar",
              "file": "campus/calendar_ext.py",
              "line": 264,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            },
            {
              "name": "academic_calendar",
              "file": "campus/calendar_ext.py",
              "line": 279,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            },
            {
              "name": "deadlines",
              "file": "campus/calendar_ext.py",
              "line": 251,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1499
                },
                {
                  "file": "init_db.py",
                  "line": 377
                }
              ]
            },
            {
              "name": "academic_calendar",
              "file": "app.py",
              "line": 1545,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            },
            {
              "name": "academic_calendar",
              "file": "app.py",
              "line": 1549,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            },
            {
              "name": "checklist_items",
              "file": "campus/calendar_ext.py",
              "line": 192,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 929
                },
                {
                  "file": "init_db.py",
                  "line": 213
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/calendar_ext.py",
              "line": 421,
              "function": "calendar_month"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 214,
              "function": "match_checklist"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 206,
              "function": "_core_words"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 225,
              "function": "checklist_detail"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 46,
              "function": "load_holidays"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 42,
              "function": "_iso"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 244,
              "function": "_to_date"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 325,
              "function": "_role_allowed"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 119,
              "function": "guess_category"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 395,
              "function": "notice_events"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 366,
              "function": "meeting_events"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 336,
              "function": "staff_events"
            },
            {
              "file": "app.py",
              "line": 4584,
              "function": "get_dashboard_source"
            },
            {
              "file": "dashboard/sources.py",
              "line": 63,
              "function": "PersonalScheduleSnapshotSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 178,
              "function": "MySQLDashboardSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 81,
              "function": "_fmt"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 285,
              "function": "list_my_events"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 263,
              "function": "_events_db"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 277,
              "function": "_insert_event"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 250,
              "function": "load_deadlines"
            },
            {
              "file": "app.py",
              "line": 1538,
              "function": "fetch_calendar_events"
            },
            {
              "file": "app.py",
              "line": 1530,
              "function": "normalize_calendar_row"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 191,
              "function": "load_checklists"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/my-events",
          "methods": [
            "POST"
          ],
          "file": "campus/calendar_ext.py",
          "line": 509,
          "function": "add_my_event",
          "tables": [
            {
              "name": "academic_calendar",
              "file": "campus/calendar_ext.py",
              "line": 290,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            },
            {
              "name": "academic_calendar",
              "file": "campus/calendar_ext.py",
              "line": 264,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            },
            {
              "name": "academic_calendar",
              "file": "campus/calendar_ext.py",
              "line": 279,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/calendar_ext.py",
              "line": 509,
              "function": "add_my_event"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 285,
              "function": "list_my_events"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 263,
              "function": "_events_db"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 277,
              "function": "_insert_event"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 244,
              "function": "_to_date"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 297,
              "function": "add_event"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 255,
              "function": "my_events_bucket"
            }
          ],
          "storage": [
            "data/campus_store.json → my_events"
          ]
        },
        {
          "url": "/api/campus/my-events/<int:event_id>",
          "methods": [
            "DELETE"
          ],
          "file": "campus/calendar_ext.py",
          "line": 532,
          "function": "delete_my_event",
          "tables": [
            {
              "name": "academic_calendar",
              "file": "campus/calendar_ext.py",
              "line": 313,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            },
            {
              "name": "academic_calendar",
              "file": "campus/calendar_ext.py",
              "line": 311,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            },
            {
              "name": "academic_calendar",
              "file": "campus/calendar_ext.py",
              "line": 264,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            },
            {
              "name": "academic_calendar",
              "file": "campus/calendar_ext.py",
              "line": 279,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/calendar_ext.py",
              "line": 532,
              "function": "delete_my_event"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 308,
              "function": "remove_event"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 255,
              "function": "my_events_bucket"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 263,
              "function": "_events_db"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 277,
              "function": "_insert_event"
            }
          ],
          "storage": [
            "data/campus_store.json → my_events"
          ]
        }
      ],
      "frontend": [
        {
          "file": "static/admin-core.html",
          "line": 2699
        },
        {
          "file": "static/admin-core.html",
          "line": 2956
        },
        {
          "file": "static/admin-core.html",
          "line": 3804
        },
        {
          "file": "static/admin-core.html",
          "line": 3820
        },
        {
          "file": "static/admin-core.html",
          "line": 3834
        },
        {
          "file": "static/admin-core.html",
          "line": 3900
        },
        {
          "file": "static/admin-core.html",
          "line": 3920
        },
        {
          "file": "static/admin.html",
          "line": 3341
        },
        {
          "file": "static/admin.html",
          "line": 3674
        },
        {
          "file": "static/admin.html",
          "line": 3735
        },
        {
          "file": "static/admin.html",
          "line": 3747
        },
        {
          "file": "static/admin.html",
          "line": 4646
        },
        {
          "file": "static/admin.html",
          "line": 4662
        },
        {
          "file": "static/admin.html",
          "line": 4676
        },
        {
          "file": "static/admin.html",
          "line": 4742
        },
        {
          "file": "static/admin.html",
          "line": 4762
        },
        {
          "file": "static/index.html",
          "line": 1054
        },
        {
          "file": "static/index.html",
          "line": 1645
        },
        {
          "file": "static/index.html",
          "line": 2418
        },
        {
          "file": "static/index.html",
          "line": 2971
        },
        {
          "file": "static/index.html",
          "line": 3204
        },
        {
          "file": "static/index.html",
          "line": 3241
        },
        {
          "file": "static/index.html",
          "line": 4639
        },
        {
          "file": "static/staff-admin.html",
          "line": 2793
        },
        {
          "file": "static/staff-admin.html",
          "line": 3136
        },
        {
          "file": "static/staff-admin.html",
          "line": 3197
        },
        {
          "file": "static/staff-admin.html",
          "line": 3209
        },
        {
          "file": "static/staff-admin.html",
          "line": 3892
        },
        {
          "file": "static/staff-admin.html",
          "line": 3908
        },
        {
          "file": "static/staff-admin.html",
          "line": 3922
        },
        {
          "file": "static/staff-admin.html",
          "line": 3988
        },
        {
          "file": "static/staff-admin.html",
          "line": 4008
        },
        {
          "file": "static/js/campus-features.js",
          "line": 94
        },
        {
          "file": "static/js/campus-features.js",
          "line": 228
        },
        {
          "file": "static/js/campus-features.js",
          "line": 240
        },
        {
          "file": "static/js/campus-shell.js",
          "line": 499
        },
        {
          "file": "static/js/campus-shell.js",
          "line": 540
        }
      ]
    },
    {
      "id": "scholarship",
      "name": "獎助學金檢核",
      "group": "校務",
      "summary": "比對獎助學金條件與學生資料，回傳符合情況或發出提醒。",
      "routes": [
        {
          "url": "/api/scholarships/match",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 3833,
          "function": "match_scholarships",
          "tables": [
            {
              "name": "scholarships",
              "file": "app.py",
              "line": 3670,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2243
                },
                {
                  "file": "init_db.py",
                  "line": 639
                }
              ]
            },
            {
              "name": "departments",
              "file": "app.py",
              "line": 3708,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            },
            {
              "name": "student_credits",
              "file": "app.py",
              "line": 3699,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2454
                },
                {
                  "file": "init_db.py",
                  "line": 104
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 3678,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 3833,
              "function": "match_scholarships"
            },
            {
              "file": "app.py",
              "line": 3663,
              "function": "_split_list"
            },
            {
              "file": "app.py",
              "line": 3750,
              "function": "evaluate_scholarship"
            },
            {
              "file": "app.py",
              "line": 3746,
              "function": "_fmt"
            },
            {
              "file": "app.py",
              "line": 3669,
              "function": "load_scholarships"
            },
            {
              "file": "app.py",
              "line": 3659,
              "function": "_num"
            },
            {
              "file": "app.py",
              "line": 3666,
              "function": "_date_str"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 3707,
              "function": "department_names"
            },
            {
              "file": "app.py",
              "line": 3697,
              "function": "latest_semester_fails"
            },
            {
              "file": "app.py",
              "line": 3676,
              "function": "load_scholarship_profile"
            },
            {
              "file": "app.py",
              "line": 1262,
              "function": "current_academic_term"
            },
            {
              "file": "app.py",
              "line": 2190,
              "function": "current_student_id"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/notify/scholarship-warning",
          "methods": [
            "POST"
          ],
          "file": "app.py",
          "line": 3936,
          "function": "notify_scholarship_and_warning",
          "tables": [
            {
              "name": "notification_log",
              "file": "app.py",
              "line": 3897,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2030
                },
                {
                  "file": "init_db.py",
                  "line": 854
                }
              ]
            },
            {
              "name": "notification_log",
              "file": "app.py",
              "line": 3906,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2030
                },
                {
                  "file": "init_db.py",
                  "line": 854
                }
              ]
            },
            {
              "name": "student_credits",
              "file": "app.py",
              "line": 3699,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2454
                },
                {
                  "file": "init_db.py",
                  "line": 104
                }
              ]
            },
            {
              "name": "student_credits",
              "file": "app.py",
              "line": 2182,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2454
                },
                {
                  "file": "init_db.py",
                  "line": 104
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 3678,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "users",
              "file": "app.py",
              "line": 3889,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "student_privacy_settings",
              "file": "app.py",
              "line": 3065,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3397
                },
                {
                  "file": "init_db.py",
                  "line": 303
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 4450,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "scholarships",
              "file": "app.py",
              "line": 3670,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2243
                },
                {
                  "file": "init_db.py",
                  "line": 639
                }
              ]
            },
            {
              "name": "departments",
              "file": "app.py",
              "line": 3708,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 3936,
              "function": "notify_scholarship_and_warning"
            },
            {
              "file": "app.py",
              "line": 3750,
              "function": "evaluate_scholarship"
            },
            {
              "file": "app.py",
              "line": 3746,
              "function": "_fmt"
            },
            {
              "file": "app.py",
              "line": 3663,
              "function": "_split_list"
            },
            {
              "file": "attendance/notify.py",
              "line": 27,
              "function": "campus_email"
            },
            {
              "file": "app.py",
              "line": 3921,
              "function": "_notify_once"
            },
            {
              "file": "app.py",
              "line": 3895,
              "function": "already_notified"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 3904,
              "function": "mark_notified"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 3912,
              "function": "_send_once"
            },
            {
              "file": "app.py",
              "line": 3697,
              "function": "latest_semester_fails"
            },
            {
              "file": "app.py",
              "line": 3149,
              "function": "compute_early_warning"
            },
            {
              "file": "app.py",
              "line": 2173,
              "function": "load_course_map"
            },
            {
              "file": "app.py",
              "line": 2206,
              "function": "summarize_credits"
            },
            {
              "file": "app.py",
              "line": 2179,
              "function": "load_student_credits"
            },
            {
              "file": "app.py",
              "line": 3676,
              "function": "load_scholarship_profile"
            },
            {
              "file": "app.py",
              "line": 1262,
              "function": "current_academic_term"
            },
            {
              "file": "app.py",
              "line": 3659,
              "function": "_num"
            },
            {
              "file": "app.py",
              "line": 3887,
              "function": "find_parent_accounts"
            },
            {
              "file": "app.py",
              "line": 3062,
              "function": "load_privacy_settings"
            },
            {
              "file": "app.py",
              "line": 4449,
              "function": "list_students"
            },
            {
              "file": "attendance/notify.py",
              "line": 73,
              "function": "get_mailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 32,
              "function": "ConsoleMailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 46,
              "function": "SmtpMailer"
            },
            {
              "file": "app.py",
              "line": 3669,
              "function": "load_scholarships"
            },
            {
              "file": "app.py",
              "line": 3666,
              "function": "_date_str"
            },
            {
              "file": "app.py",
              "line": 3707,
              "function": "department_names"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/scholarships/<int:sch_id>/apply",
          "methods": [
            "POST"
          ],
          "file": "scholarship_apply/__init__.py",
          "line": 234,
          "function": "apply",
          "tables": [
            {
              "name": "scholarship_applications",
              "file": "scholarship_apply/__init__.py",
              "line": 257,
              "schema": [
                {
                  "file": "init_db.py",
                  "line": 662
                }
              ]
            },
            {
              "name": "scholarship_applications",
              "file": "scholarship_apply/__init__.py",
              "line": 133,
              "schema": [
                {
                  "file": "init_db.py",
                  "line": 662
                }
              ]
            },
            {
              "name": "scholarship_applications",
              "file": "scholarship_apply/__init__.py",
              "line": 68,
              "schema": [
                {
                  "file": "init_db.py",
                  "line": 662
                }
              ]
            },
            {
              "name": "scholarship_applications",
              "file": "scholarship_apply/__init__.py",
              "line": 121,
              "schema": [
                {
                  "file": "init_db.py",
                  "line": 662
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "scholarship_apply/__init__.py",
              "line": 234,
              "function": "apply"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 131,
              "function": "get_application"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 108,
              "function": "_row"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 63,
              "function": "_ensure_table"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 207,
              "function": "public_view"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 119,
              "function": "load_applications"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 83,
              "function": "_error"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 87,
              "function": "_now"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 185,
              "function": "store_files"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 158,
              "function": "check_files"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/scholarships/applications/mine",
          "methods": [
            "GET"
          ],
          "file": "scholarship_apply/__init__.py",
          "line": 273,
          "function": "mine",
          "tables": [
            {
              "name": "scholarship_applications",
              "file": "scholarship_apply/__init__.py",
              "line": 121,
              "schema": [
                {
                  "file": "init_db.py",
                  "line": 662
                }
              ]
            },
            {
              "name": "scholarship_applications",
              "file": "scholarship_apply/__init__.py",
              "line": 68,
              "schema": [
                {
                  "file": "init_db.py",
                  "line": 662
                }
              ]
            }
          ],
          "files": [
            {
              "file": "scholarship_apply/__init__.py",
              "line": 273,
              "function": "mine"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 119,
              "function": "load_applications"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 108,
              "function": "_row"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 63,
              "function": "_ensure_table"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 207,
              "function": "public_view"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 83,
              "function": "_error"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 216,
              "function": "_auth"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/scholarships/applications/<int:app_id>/withdraw",
          "methods": [
            "POST"
          ],
          "file": "scholarship_apply/__init__.py",
          "line": 284,
          "function": "withdraw",
          "tables": [
            {
              "name": "scholarship_applications",
              "file": "scholarship_apply/__init__.py",
              "line": 143,
              "schema": [
                {
                  "file": "init_db.py",
                  "line": 662
                }
              ]
            },
            {
              "name": "scholarship_applications",
              "file": "scholarship_apply/__init__.py",
              "line": 68,
              "schema": [
                {
                  "file": "init_db.py",
                  "line": 662
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "scholarship_applications",
              "file": "scholarship_apply/__init__.py",
              "line": 133,
              "schema": [
                {
                  "file": "init_db.py",
                  "line": 662
                }
              ]
            }
          ],
          "files": [
            {
              "file": "scholarship_apply/__init__.py",
              "line": 284,
              "function": "withdraw"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 83,
              "function": "_error"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 139,
              "function": "save_status"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 63,
              "function": "_ensure_table"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 131,
              "function": "get_application"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 108,
              "function": "_row"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 216,
              "function": "_auth"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/scholarships/applications/<int:app_id>/files/<int:index>",
          "methods": [
            "GET"
          ],
          "file": "scholarship_apply/__init__.py",
          "line": 298,
          "function": "download_file",
          "tables": [
            {
              "name": "scholarship_applications",
              "file": "scholarship_apply/__init__.py",
              "line": 133,
              "schema": [
                {
                  "file": "init_db.py",
                  "line": 662
                }
              ]
            },
            {
              "name": "scholarship_applications",
              "file": "scholarship_apply/__init__.py",
              "line": 68,
              "schema": [
                {
                  "file": "init_db.py",
                  "line": 662
                }
              ]
            }
          ],
          "files": [
            {
              "file": "scholarship_apply/__init__.py",
              "line": 298,
              "function": "download_file"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 225,
              "function": "_can_view"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 131,
              "function": "get_application"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 108,
              "function": "_row"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 63,
              "function": "_ensure_table"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 216,
              "function": "_auth"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 83,
              "function": "_error"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/scholarship-applications",
          "methods": [
            "GET"
          ],
          "file": "scholarship_apply/__init__.py",
          "line": 312,
          "function": "review_list",
          "tables": [
            {
              "name": "scholarship_applications",
              "file": "scholarship_apply/__init__.py",
              "line": 121,
              "schema": [
                {
                  "file": "init_db.py",
                  "line": 662
                }
              ]
            },
            {
              "name": "scholarship_applications",
              "file": "scholarship_apply/__init__.py",
              "line": 68,
              "schema": [
                {
                  "file": "init_db.py",
                  "line": 662
                }
              ]
            }
          ],
          "files": [
            {
              "file": "scholarship_apply/__init__.py",
              "line": 312,
              "function": "review_list"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 207,
              "function": "public_view"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 119,
              "function": "load_applications"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 108,
              "function": "_row"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 63,
              "function": "_ensure_table"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 216,
              "function": "_auth"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 83,
              "function": "_error"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/scholarship-applications/<int:app_id>/review",
          "methods": [
            "POST"
          ],
          "file": "scholarship_apply/__init__.py",
          "line": 322,
          "function": "review",
          "tables": [
            {
              "name": "scholarship_applications",
              "file": "scholarship_apply/__init__.py",
              "line": 133,
              "schema": [
                {
                  "file": "init_db.py",
                  "line": 662
                }
              ]
            },
            {
              "name": "scholarship_applications",
              "file": "scholarship_apply/__init__.py",
              "line": 68,
              "schema": [
                {
                  "file": "init_db.py",
                  "line": 662
                }
              ]
            },
            {
              "name": "scholarship_applications",
              "file": "scholarship_apply/__init__.py",
              "line": 143,
              "schema": [
                {
                  "file": "init_db.py",
                  "line": 662
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "scholarship_apply/__init__.py",
              "line": 322,
              "function": "review"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 131,
              "function": "get_application"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 108,
              "function": "_row"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 63,
              "function": "_ensure_table"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 207,
              "function": "public_view"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 83,
              "function": "_error"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 139,
              "function": "save_status"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 198,
              "function": "make_stamp"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 87,
              "function": "_now"
            },
            {
              "file": "app.py",
              "line": 5201,
              "function": "notify_student"
            },
            {
              "file": "attendance/notify.py",
              "line": 73,
              "function": "get_mailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 32,
              "function": "ConsoleMailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 46,
              "function": "SmtpMailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 27,
              "function": "campus_email"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 216,
              "function": "_auth"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/scholarships/stamp/<code>",
          "methods": [
            "GET"
          ],
          "file": "scholarship_apply/__init__.py",
          "line": 391,
          "function": "verify_stamp",
          "tables": [
            {
              "name": "scholarship_applications",
              "file": "scholarship_apply/__init__.py",
              "line": 121,
              "schema": [
                {
                  "file": "init_db.py",
                  "line": 662
                }
              ]
            },
            {
              "name": "scholarship_applications",
              "file": "scholarship_apply/__init__.py",
              "line": 68,
              "schema": [
                {
                  "file": "init_db.py",
                  "line": 662
                }
              ]
            }
          ],
          "files": [
            {
              "file": "scholarship_apply/__init__.py",
              "line": 391,
              "function": "verify_stamp"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 198,
              "function": "make_stamp"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 119,
              "function": "load_applications"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 108,
              "function": "_row"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "scholarship_apply/__init__.py",
              "line": 63,
              "function": "_ensure_table"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            }
          ],
          "storage": []
        }
      ],
      "frontend": [
        {
          "file": "static/admin-core.html",
          "line": 4073
        },
        {
          "file": "static/admin.html",
          "line": 4917
        },
        {
          "file": "static/index.html",
          "line": 1788
        },
        {
          "file": "static/staff-admin.html",
          "line": 4163
        },
        {
          "file": "static/js/campus-life.js",
          "line": 13
        },
        {
          "file": "static/js/campus-life.js",
          "line": 19
        },
        {
          "file": "static/js/campus-life.js",
          "line": 88
        },
        {
          "file": "static/js/campus-life.js",
          "line": 140
        },
        {
          "file": "static/js/campus-life.js",
          "line": 149
        },
        {
          "file": "static/js/campus-life.js",
          "line": 155
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 64
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 344
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 410
        }
      ]
    },
    {
      "id": "services",
      "name": "宿舍與總務申請",
      "group": "校務",
      "summary": "檢查申請內容與權限，記錄送件及審核進度。",
      "routes": [
        {
          "url": "/api/campus/dorm/beds",
          "methods": [
            "GET"
          ],
          "file": "campus/services.py",
          "line": 312,
          "function": "dorm_beds",
          "tables": [],
          "files": [
            {
              "file": "campus/services.py",
              "line": 312,
              "function": "dorm_beds"
            },
            {
              "file": "campus/services.py",
              "line": 296,
              "function": "dorm_bed_catalog"
            },
            {
              "file": "campus/services.py",
              "line": 279,
              "function": "dorm_apps"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/dorm/mine",
          "methods": [
            "GET"
          ],
          "file": "campus/services.py",
          "line": 318,
          "function": "dorm_mine",
          "tables": [],
          "files": [
            {
              "file": "campus/services.py",
              "line": 318,
              "function": "dorm_mine"
            },
            {
              "file": "campus/services.py",
              "line": 279,
              "function": "dorm_apps"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/dorm/apply",
          "methods": [
            "POST"
          ],
          "file": "campus/services.py",
          "line": 328,
          "function": "dorm_apply",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/services.py",
              "line": 328,
              "function": "dorm_apply"
            },
            {
              "file": "campus/services.py",
              "line": 279,
              "function": "dorm_apps"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/dorm/applications",
          "methods": [
            "GET"
          ],
          "file": "campus/services.py",
          "line": 364,
          "function": "dorm_all",
          "tables": [],
          "files": [
            {
              "file": "campus/services.py",
              "line": 364,
              "function": "dorm_all"
            },
            {
              "file": "campus/services.py",
              "line": 279,
              "function": "dorm_apps"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/dorm/applications/<int:app_id>",
          "methods": [
            "POST"
          ],
          "file": "campus/services.py",
          "line": 371,
          "function": "dorm_update",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/services.py",
              "line": 371,
              "function": "dorm_update"
            },
            {
              "file": "campus/services.py",
              "line": 279,
              "function": "dorm_apps"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            }
          ],
          "storage": []
        }
      ],
      "frontend": [
        {
          "file": "static/js/campus-life.js",
          "line": 265
        },
        {
          "file": "static/js/campus-life.js",
          "line": 306
        },
        {
          "file": "static/js/campus-life.js",
          "line": 320
        },
        {
          "file": "static/js/campus-life.js",
          "line": 379
        },
        {
          "file": "static/js/campus-life.js",
          "line": 431
        }
      ]
    },
    {
      "id": "reports",
      "name": "報表與文件下載",
      "group": "校務",
      "summary": "依報表種類與查詢條件整理資料，提供檢視或下載。",
      "routes": [
        {
          "url": "/api/campus/reports/categories",
          "methods": [
            "GET"
          ],
          "file": "campus/reports.py",
          "line": 74,
          "function": "list_categories",
          "tables": [],
          "files": [
            {
              "file": "campus/reports.py",
              "line": 74,
              "function": "list_categories"
            },
            {
              "file": "campus/reports.py",
              "line": 28,
              "function": "files"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/reports",
          "methods": [
            "GET"
          ],
          "file": "campus/reports.py",
          "line": 80,
          "function": "list_files",
          "tables": [],
          "files": [
            {
              "file": "campus/reports.py",
              "line": 80,
              "function": "list_files"
            },
            {
              "file": "campus/reports.py",
              "line": 62,
              "function": "_public_file"
            },
            {
              "file": "campus/reports.py",
              "line": 58,
              "function": "_is_favorited"
            },
            {
              "file": "campus/reports.py",
              "line": 40,
              "function": "favorites"
            },
            {
              "file": "campus/reports.py",
              "line": 44,
              "function": "_can_access"
            },
            {
              "file": "campus/reports.py",
              "line": 28,
              "function": "files"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/reports/my/favorites",
          "methods": [
            "GET"
          ],
          "file": "campus/reports.py",
          "line": 93,
          "function": "my_favorites",
          "tables": [],
          "files": [
            {
              "file": "campus/reports.py",
              "line": 93,
              "function": "my_favorites"
            },
            {
              "file": "campus/reports.py",
              "line": 62,
              "function": "_public_file"
            },
            {
              "file": "campus/reports.py",
              "line": 58,
              "function": "_is_favorited"
            },
            {
              "file": "campus/reports.py",
              "line": 40,
              "function": "favorites"
            },
            {
              "file": "campus/reports.py",
              "line": 44,
              "function": "_can_access"
            },
            {
              "file": "campus/reports.py",
              "line": 28,
              "function": "files"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/reports/<int:file_id>",
          "methods": [
            "GET"
          ],
          "file": "campus/reports.py",
          "line": 103,
          "function": "get_file",
          "tables": [],
          "files": [
            {
              "file": "campus/reports.py",
              "line": 103,
              "function": "get_file"
            },
            {
              "file": "campus/reports.py",
              "line": 28,
              "function": "files"
            },
            {
              "file": "campus/reports.py",
              "line": 62,
              "function": "_public_file"
            },
            {
              "file": "campus/reports.py",
              "line": 58,
              "function": "_is_favorited"
            },
            {
              "file": "campus/reports.py",
              "line": 40,
              "function": "favorites"
            },
            {
              "file": "campus/reports.py",
              "line": 44,
              "function": "_can_access"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/reports",
          "methods": [
            "POST"
          ],
          "file": "campus/reports.py",
          "line": 115,
          "function": "upload_file",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/reports.py",
              "line": 115,
              "function": "upload_file"
            },
            {
              "file": "campus/reports.py",
              "line": 62,
              "function": "_public_file"
            },
            {
              "file": "campus/reports.py",
              "line": 58,
              "function": "_is_favorited"
            },
            {
              "file": "campus/reports.py",
              "line": 40,
              "function": "favorites"
            },
            {
              "file": "campus/reports.py",
              "line": 226,
              "function": "notify_category_watchers"
            },
            {
              "file": "attendance/notify.py",
              "line": 27,
              "function": "campus_email"
            },
            {
              "file": "campus/reports.py",
              "line": 28,
              "function": "files"
            },
            {
              "file": "attendance/notify.py",
              "line": 73,
              "function": "get_mailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 32,
              "function": "ConsoleMailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 46,
              "function": "SmtpMailer"
            },
            {
              "file": "campus/reports.py",
              "line": 36,
              "function": "download_logs"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 121,
              "function": "save_uploaded_file"
            },
            {
              "file": "app.py",
              "line": 118,
              "function": "allowed_file"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/reports/<int:file_id>",
          "methods": [
            "DELETE"
          ],
          "file": "campus/reports.py",
          "line": 148,
          "function": "delete_file",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/reports.py",
              "line": 148,
              "function": "delete_file"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/reports/<int:file_id>/download",
          "methods": [
            "GET"
          ],
          "file": "campus/reports.py",
          "line": 157,
          "function": "download_file",
          "tables": [],
          "files": [
            {
              "file": "campus/reports.py",
              "line": 157,
              "function": "download_file"
            },
            {
              "file": "campus/reports.py",
              "line": 28,
              "function": "files"
            },
            {
              "file": "campus/reports.py",
              "line": 44,
              "function": "_can_access"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/reports/<int:file_id>/favorite",
          "methods": [
            "POST"
          ],
          "file": "campus/reports.py",
          "line": 181,
          "function": "add_favorite",
          "tables": [],
          "files": [
            {
              "file": "campus/reports.py",
              "line": 181,
              "function": "add_favorite"
            },
            {
              "file": "campus/reports.py",
              "line": 28,
              "function": "files"
            },
            {
              "file": "campus/reports.py",
              "line": 58,
              "function": "_is_favorited"
            },
            {
              "file": "campus/reports.py",
              "line": 40,
              "function": "favorites"
            },
            {
              "file": "campus/reports.py",
              "line": 44,
              "function": "_can_access"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/reports/<int:file_id>/favorite",
          "methods": [
            "DELETE"
          ],
          "file": "campus/reports.py",
          "line": 196,
          "function": "remove_favorite",
          "tables": [],
          "files": [
            {
              "file": "campus/reports.py",
              "line": 196,
              "function": "remove_favorite"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/reports/<int:file_id>/stats",
          "methods": [
            "GET"
          ],
          "file": "campus/reports.py",
          "line": 203,
          "function": "file_stats",
          "tables": [],
          "files": [
            {
              "file": "campus/reports.py",
              "line": 203,
              "function": "file_stats"
            },
            {
              "file": "campus/reports.py",
              "line": 40,
              "function": "favorites"
            },
            {
              "file": "campus/reports.py",
              "line": 62,
              "function": "_public_file"
            },
            {
              "file": "campus/reports.py",
              "line": 58,
              "function": "_is_favorited"
            },
            {
              "file": "campus/reports.py",
              "line": 28,
              "function": "files"
            },
            {
              "file": "campus/reports.py",
              "line": 32,
              "function": "view_logs"
            },
            {
              "file": "campus/reports.py",
              "line": 36,
              "function": "download_logs"
            }
          ],
          "storage": []
        }
      ],
      "frontend": [
        {
          "file": "static/js/reports.js",
          "line": 16
        },
        {
          "file": "static/js/reports.js",
          "line": 17
        },
        {
          "file": "static/js/reports.js",
          "line": 73
        },
        {
          "file": "static/js/reports.js",
          "line": 97
        },
        {
          "file": "static/js/reports.js",
          "line": 145
        },
        {
          "file": "static/js/reports.js",
          "line": 160
        },
        {
          "file": "static/js/reports.js",
          "line": 168
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 1135
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 1136
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 1160
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 1184
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 1196
        }
      ]
    },
    {
      "id": "rent",
      "name": "教室與櫃子租借",
      "group": "校園生活",
      "summary": "查詢空間與時段，檢查借用限制後保存預約。",
      "routes": [
        {
          "url": "/api/campus/rooms",
          "methods": [
            "GET"
          ],
          "file": "campus/facilities.py",
          "line": 438,
          "function": "rooms_availability",
          "tables": [
            {
              "name": "class_schedule",
              "file": "campus/facilities.py",
              "line": 200,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/facilities.py",
              "line": 438,
              "function": "rooms_availability"
            },
            {
              "file": "campus/facilities.py",
              "line": 214,
              "function": "room_code"
            },
            {
              "file": "campus/facilities.py",
              "line": 433,
              "function": "bookings"
            },
            {
              "file": "campus/facilities.py",
              "line": 178,
              "function": "load_rooms"
            },
            {
              "file": "campus/facilities.py",
              "line": 163,
              "function": "_map_config"
            },
            {
              "file": "campus/facilities.py",
              "line": 199,
              "function": "load_schedule"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            }
          ],
          "storage": [
            "data/campus_store.json → campus_map_config",
            "data/campus_store.json → class_schedule"
          ]
        },
        {
          "url": "/api/campus/rooms/book",
          "methods": [
            "POST"
          ],
          "file": "campus/facilities.py",
          "line": 467,
          "function": "book_room",
          "tables": [
            {
              "name": "class_schedule",
              "file": "campus/facilities.py",
              "line": 200,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/facilities.py",
              "line": 467,
              "function": "book_room"
            },
            {
              "file": "campus/facilities.py",
              "line": 214,
              "function": "room_code"
            },
            {
              "file": "campus/facilities.py",
              "line": 178,
              "function": "load_rooms"
            },
            {
              "file": "campus/facilities.py",
              "line": 163,
              "function": "_map_config"
            },
            {
              "file": "campus/facilities.py",
              "line": 433,
              "function": "bookings"
            },
            {
              "file": "campus/facilities.py",
              "line": 199,
              "function": "load_schedule"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            }
          ],
          "storage": [
            "data/campus_store.json → campus_map_config",
            "data/campus_store.json → class_schedule"
          ]
        },
        {
          "url": "/api/campus/rooms/bookings",
          "methods": [
            "GET"
          ],
          "file": "campus/facilities.py",
          "line": 513,
          "function": "my_bookings",
          "tables": [],
          "files": [
            {
              "file": "campus/facilities.py",
              "line": 513,
              "function": "my_bookings"
            },
            {
              "file": "campus/facilities.py",
              "line": 433,
              "function": "bookings"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/rooms/bookings/<int:booking_id>",
          "methods": [
            "POST"
          ],
          "file": "campus/facilities.py",
          "line": 527,
          "function": "update_booking",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/facilities.py",
              "line": 527,
              "function": "update_booking"
            },
            {
              "file": "campus/facilities.py",
              "line": 433,
              "function": "bookings"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/lockers",
          "methods": [
            "GET"
          ],
          "file": "campus/facilities.py",
          "line": 570,
          "function": "list_lockers",
          "tables": [],
          "files": [
            {
              "file": "campus/facilities.py",
              "line": 570,
              "function": "list_lockers"
            },
            {
              "file": "campus/facilities.py",
              "line": 557,
              "function": "expire_holds"
            },
            {
              "file": "campus/facilities.py",
              "line": 553,
              "function": "lockers"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/lockers/<locker_id>/reserve",
          "methods": [
            "POST"
          ],
          "file": "campus/facilities.py",
          "line": 590,
          "function": "reserve_locker",
          "tables": [],
          "files": [
            {
              "file": "campus/facilities.py",
              "line": 590,
              "function": "reserve_locker"
            },
            {
              "file": "campus/facilities.py",
              "line": 557,
              "function": "expire_holds"
            },
            {
              "file": "campus/facilities.py",
              "line": 553,
              "function": "lockers"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/lockers/<locker_id>/cancel",
          "methods": [
            "POST"
          ],
          "file": "campus/facilities.py",
          "line": 608,
          "function": "cancel_locker",
          "tables": [],
          "files": [
            {
              "file": "campus/facilities.py",
              "line": 608,
              "function": "cancel_locker"
            },
            {
              "file": "campus/facilities.py",
              "line": 553,
              "function": "lockers"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/lockers/admin",
          "methods": [
            "GET"
          ],
          "file": "campus/facilities.py",
          "line": 622,
          "function": "lockers_admin",
          "tables": [],
          "files": [
            {
              "file": "campus/facilities.py",
              "line": 622,
              "function": "lockers_admin"
            },
            {
              "file": "campus/facilities.py",
              "line": 557,
              "function": "expire_holds"
            },
            {
              "file": "campus/facilities.py",
              "line": 553,
              "function": "lockers"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/lockers/<locker_id>/paid",
          "methods": [
            "POST"
          ],
          "file": "campus/facilities.py",
          "line": 641,
          "function": "locker_paid",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/facilities.py",
              "line": 641,
              "function": "locker_paid"
            },
            {
              "file": "campus/facilities.py",
              "line": 553,
              "function": "lockers"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            }
          ],
          "storage": []
        }
      ],
      "frontend": [
        {
          "file": "static/admin-core.html",
          "line": 2710
        },
        {
          "file": "static/admin-core.html",
          "line": 2727
        },
        {
          "file": "static/admin-core.html",
          "line": 2758
        },
        {
          "file": "static/admin-core.html",
          "line": 2773
        },
        {
          "file": "static/admin.html",
          "line": 3352
        },
        {
          "file": "static/admin.html",
          "line": 3369
        },
        {
          "file": "static/admin.html",
          "line": 3400
        },
        {
          "file": "static/admin.html",
          "line": 3415
        },
        {
          "file": "static/staff-admin.html",
          "line": 2804
        },
        {
          "file": "static/staff-admin.html",
          "line": 2821
        },
        {
          "file": "static/staff-admin.html",
          "line": 2852
        },
        {
          "file": "static/staff-admin.html",
          "line": 2867
        },
        {
          "file": "static/js/campus-life.js",
          "line": 530
        },
        {
          "file": "static/js/campus-life.js",
          "line": 587
        },
        {
          "file": "static/js/campus-life.js",
          "line": 598
        },
        {
          "file": "static/js/campus-life.js",
          "line": 612
        },
        {
          "file": "static/js/campus-life.js",
          "line": 623
        },
        {
          "file": "static/js/campus-life.js",
          "line": 652
        },
        {
          "file": "static/js/campus-life.js",
          "line": 658
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 68
        }
      ]
    },
    {
      "id": "map",
      "name": "地圖、辦公室與交通",
      "group": "校園生活",
      "summary": "讀取並由後台動態維護校園大樓、教室、處室地圖與生活交通資訊。",
      "routes": [
        {
          "url": "/api/campus/map",
          "methods": [
            "GET"
          ],
          "file": "campus/facilities.py",
          "line": 249,
          "function": "campus_map",
          "tables": [
            {
              "name": "class_schedule",
              "file": "campus/facilities.py",
              "line": 200,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/facilities.py",
              "line": 249,
              "function": "campus_map"
            },
            {
              "file": "campus/facilities.py",
              "line": 219,
              "function": "_norm_teacher_name"
            },
            {
              "file": "campus/facilities.py",
              "line": 224,
              "function": "published_teachers"
            },
            {
              "file": "campus/facilities.py",
              "line": 199,
              "function": "load_schedule"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/facilities.py",
              "line": 186,
              "function": "load_gate"
            },
            {
              "file": "campus/facilities.py",
              "line": 163,
              "function": "_map_config"
            },
            {
              "file": "campus/facilities.py",
              "line": 182,
              "function": "load_offices"
            },
            {
              "file": "campus/facilities.py",
              "line": 178,
              "function": "load_rooms"
            },
            {
              "file": "campus/facilities.py",
              "line": 174,
              "function": "load_buildings"
            }
          ],
          "storage": [
            "data/campus_store.json → campus_map_config",
            "data/campus_store.json → class_schedule"
          ]
        },
        {
          "url": "/api/campus/map/find",
          "methods": [
            "GET"
          ],
          "file": "campus/facilities.py",
          "line": 279,
          "function": "find_place",
          "tables": [
            {
              "name": "class_schedule",
              "file": "campus/facilities.py",
              "line": 200,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/facilities.py",
              "line": 279,
              "function": "find_place"
            },
            {
              "file": "campus/facilities.py",
              "line": 214,
              "function": "room_code"
            },
            {
              "file": "campus/facilities.py",
              "line": 224,
              "function": "published_teachers"
            },
            {
              "file": "campus/facilities.py",
              "line": 199,
              "function": "load_schedule"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/facilities.py",
              "line": 219,
              "function": "_norm_teacher_name"
            },
            {
              "file": "campus/facilities.py",
              "line": 182,
              "function": "load_offices"
            },
            {
              "file": "campus/facilities.py",
              "line": 163,
              "function": "_map_config"
            },
            {
              "file": "campus/facilities.py",
              "line": 178,
              "function": "load_rooms"
            },
            {
              "file": "campus/facilities.py",
              "line": 174,
              "function": "load_buildings"
            }
          ],
          "storage": [
            "data/campus_store.json → campus_map_config",
            "data/campus_store.json → class_schedule"
          ]
        },
        {
          "url": "/api/admin/campus-map",
          "methods": [
            "GET"
          ],
          "file": "campus/facilities.py",
          "line": 675,
          "function": "admin_get_campus_map",
          "tables": [],
          "files": [
            {
              "file": "campus/facilities.py",
              "line": 675,
              "function": "admin_get_campus_map"
            },
            {
              "file": "campus/facilities.py",
              "line": 186,
              "function": "load_gate"
            },
            {
              "file": "campus/facilities.py",
              "line": 163,
              "function": "_map_config"
            },
            {
              "file": "campus/facilities.py",
              "line": 182,
              "function": "load_offices"
            },
            {
              "file": "campus/facilities.py",
              "line": 178,
              "function": "load_rooms"
            },
            {
              "file": "campus/facilities.py",
              "line": 174,
              "function": "load_buildings"
            },
            {
              "file": "campus/facilities.py",
              "line": 654,
              "function": "_deny_dorm_only_map"
            }
          ],
          "storage": [
            "data/campus_store.json → campus_map_config"
          ]
        },
        {
          "url": "/api/admin/campus-map/buildings",
          "methods": [
            "POST"
          ],
          "file": "campus/facilities.py",
          "line": 684,
          "function": "admin_create_building",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/facilities.py",
              "line": 684,
              "function": "admin_create_building"
            },
            {
              "file": "campus/facilities.py",
              "line": 174,
              "function": "load_buildings"
            },
            {
              "file": "campus/facilities.py",
              "line": 163,
              "function": "_map_config"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/facilities.py",
              "line": 661,
              "function": "_parse_int"
            },
            {
              "file": "campus/facilities.py",
              "line": 654,
              "function": "_deny_dorm_only_map"
            }
          ],
          "storage": [
            "data/campus_store.json → campus_map_config"
          ]
        },
        {
          "url": "/api/admin/campus-map/buildings/<code>",
          "methods": [
            "PUT"
          ],
          "file": "campus/facilities.py",
          "line": 724,
          "function": "admin_update_building",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/facilities.py",
              "line": 724,
              "function": "admin_update_building"
            },
            {
              "file": "campus/facilities.py",
              "line": 661,
              "function": "_parse_int"
            },
            {
              "file": "campus/facilities.py",
              "line": 174,
              "function": "load_buildings"
            },
            {
              "file": "campus/facilities.py",
              "line": 163,
              "function": "_map_config"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/facilities.py",
              "line": 654,
              "function": "_deny_dorm_only_map"
            }
          ],
          "storage": [
            "data/campus_store.json → campus_map_config"
          ]
        },
        {
          "url": "/api/admin/campus-map/buildings/<code>",
          "methods": [
            "DELETE"
          ],
          "file": "campus/facilities.py",
          "line": 764,
          "function": "admin_delete_building",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/facilities.py",
              "line": 764,
              "function": "admin_delete_building"
            },
            {
              "file": "campus/facilities.py",
              "line": 182,
              "function": "load_offices"
            },
            {
              "file": "campus/facilities.py",
              "line": 163,
              "function": "_map_config"
            },
            {
              "file": "campus/facilities.py",
              "line": 178,
              "function": "load_rooms"
            },
            {
              "file": "campus/facilities.py",
              "line": 174,
              "function": "load_buildings"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/facilities.py",
              "line": 654,
              "function": "_deny_dorm_only_map"
            }
          ],
          "storage": [
            "data/campus_store.json → campus_map_config"
          ]
        },
        {
          "url": "/api/admin/campus-map/rooms",
          "methods": [
            "POST"
          ],
          "file": "campus/facilities.py",
          "line": 823,
          "function": "admin_create_room",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/facilities.py",
              "line": 823,
              "function": "admin_create_room"
            },
            {
              "file": "campus/facilities.py",
              "line": 174,
              "function": "load_buildings"
            },
            {
              "file": "campus/facilities.py",
              "line": 163,
              "function": "_map_config"
            },
            {
              "file": "campus/facilities.py",
              "line": 178,
              "function": "load_rooms"
            },
            {
              "file": "campus/facilities.py",
              "line": 785,
              "function": "_parse_room_payload"
            },
            {
              "file": "campus/facilities.py",
              "line": 661,
              "function": "_parse_int"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/facilities.py",
              "line": 654,
              "function": "_deny_dorm_only_map"
            }
          ],
          "storage": [
            "data/campus_store.json → campus_map_config"
          ]
        },
        {
          "url": "/api/admin/campus-map/rooms/<room_id>",
          "methods": [
            "PUT"
          ],
          "file": "campus/facilities.py",
          "line": 844,
          "function": "admin_update_room",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/facilities.py",
              "line": 844,
              "function": "admin_update_room"
            },
            {
              "file": "campus/facilities.py",
              "line": 174,
              "function": "load_buildings"
            },
            {
              "file": "campus/facilities.py",
              "line": 163,
              "function": "_map_config"
            },
            {
              "file": "campus/facilities.py",
              "line": 785,
              "function": "_parse_room_payload"
            },
            {
              "file": "campus/facilities.py",
              "line": 661,
              "function": "_parse_int"
            },
            {
              "file": "campus/facilities.py",
              "line": 178,
              "function": "load_rooms"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/facilities.py",
              "line": 654,
              "function": "_deny_dorm_only_map"
            }
          ],
          "storage": [
            "data/campus_store.json → campus_map_config"
          ]
        },
        {
          "url": "/api/admin/campus-map/rooms/<room_id>",
          "methods": [
            "DELETE"
          ],
          "file": "campus/facilities.py",
          "line": 872,
          "function": "admin_delete_room",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/facilities.py",
              "line": 872,
              "function": "admin_delete_room"
            },
            {
              "file": "campus/facilities.py",
              "line": 178,
              "function": "load_rooms"
            },
            {
              "file": "campus/facilities.py",
              "line": 163,
              "function": "_map_config"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/facilities.py",
              "line": 654,
              "function": "_deny_dorm_only_map"
            }
          ],
          "storage": [
            "data/campus_store.json → campus_map_config"
          ]
        },
        {
          "url": "/api/admin/campus-map/offices",
          "methods": [
            "POST"
          ],
          "file": "campus/facilities.py",
          "line": 891,
          "function": "admin_create_office",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/facilities.py",
              "line": 891,
              "function": "admin_create_office"
            },
            {
              "file": "campus/facilities.py",
              "line": 174,
              "function": "load_buildings"
            },
            {
              "file": "campus/facilities.py",
              "line": 163,
              "function": "_map_config"
            },
            {
              "file": "campus/facilities.py",
              "line": 182,
              "function": "load_offices"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/facilities.py",
              "line": 654,
              "function": "_deny_dorm_only_map"
            }
          ],
          "storage": [
            "data/campus_store.json → campus_map_config"
          ]
        },
        {
          "url": "/api/admin/campus-map/offices/<int:office_id>",
          "methods": [
            "PUT"
          ],
          "file": "campus/facilities.py",
          "line": 919,
          "function": "admin_update_office",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/facilities.py",
              "line": 919,
              "function": "admin_update_office"
            },
            {
              "file": "campus/facilities.py",
              "line": 174,
              "function": "load_buildings"
            },
            {
              "file": "campus/facilities.py",
              "line": 163,
              "function": "_map_config"
            },
            {
              "file": "campus/facilities.py",
              "line": 182,
              "function": "load_offices"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/facilities.py",
              "line": 654,
              "function": "_deny_dorm_only_map"
            }
          ],
          "storage": [
            "data/campus_store.json → campus_map_config"
          ]
        },
        {
          "url": "/api/admin/campus-map/offices/<int:office_id>",
          "methods": [
            "DELETE"
          ],
          "file": "campus/facilities.py",
          "line": 948,
          "function": "admin_delete_office",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/facilities.py",
              "line": 948,
              "function": "admin_delete_office"
            },
            {
              "file": "campus/facilities.py",
              "line": 182,
              "function": "load_offices"
            },
            {
              "file": "campus/facilities.py",
              "line": 163,
              "function": "_map_config"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/facilities.py",
              "line": 654,
              "function": "_deny_dorm_only_map"
            }
          ],
          "storage": [
            "data/campus_store.json → campus_map_config"
          ]
        },
        {
          "url": "/api/campus/weather",
          "methods": [
            "GET"
          ],
          "file": "campus/info.py",
          "line": 114,
          "function": "weather",
          "tables": [],
          "files": [
            {
              "file": "campus/info.py",
              "line": 114,
              "function": "weather"
            },
            {
              "file": "campus/info.py",
              "line": 94,
              "function": "load_cwa"
            },
            {
              "file": "campus/info.py",
              "line": 49,
              "function": "_advice"
            },
            {
              "file": "campus/info.py",
              "line": 34,
              "function": "_get_json"
            },
            {
              "file": "campus/info.py",
              "line": 40,
              "function": "_cached"
            }
          ],
          "storage": []
        }
      ],
      "frontend": [
        {
          "file": "static/js/admin-core.js",
          "line": 2980
        },
        {
          "file": "static/js/admin-core.js",
          "line": 3072
        },
        {
          "file": "static/js/admin-core.js",
          "line": 3085
        },
        {
          "file": "static/js/admin-core.js",
          "line": 3153
        },
        {
          "file": "static/js/admin-core.js",
          "line": 3166
        },
        {
          "file": "static/js/admin-core.js",
          "line": 3221
        },
        {
          "file": "static/js/admin-core.js",
          "line": 3235
        },
        {
          "file": "static/js/campus-life.js",
          "line": 670
        },
        {
          "file": "static/js/campus-life.js",
          "line": 747
        },
        {
          "file": "static/js/campus-life.js",
          "line": 817
        },
        {
          "file": "static/js/campus-shell.js",
          "line": 516
        }
      ]
    },
    {
      "id": "links",
      "name": "常用系統連結",
      "group": "校園生活",
      "summary": "讀取或維護常用連結，供使用者開啟外部系統。",
      "routes": [
        {
          "url": "/api/links",
          "methods": [
            "GET",
            "POST"
          ],
          "file": "app.py",
          "line": 3608,
          "function": "manage_quick_links",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 3608,
              "function": "manage_quick_links"
            },
            {
              "file": "app.py",
              "line": 3578,
              "function": "save_quick_links"
            },
            {
              "file": "app.py",
              "line": 3585,
              "function": "parse_link_payload"
            },
            {
              "file": "app.py",
              "line": 3572,
              "function": "load_quick_links"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 296,
              "function": "write_roles_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/links/<int:link_id>",
          "methods": [
            "PUT",
            "DELETE"
          ],
          "file": "app.py",
          "line": 3625,
          "function": "update_or_delete_quick_link",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 3625,
              "function": "update_or_delete_quick_link"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 3578,
              "function": "save_quick_links"
            },
            {
              "file": "app.py",
              "line": 3585,
              "function": "parse_link_payload"
            },
            {
              "file": "app.py",
              "line": 3572,
              "function": "load_quick_links"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        }
      ],
      "frontend": [
        {
          "file": "static/admin-core.html",
          "line": 3702
        },
        {
          "file": "static/admin-core.html",
          "line": 3769
        },
        {
          "file": "static/admin-core.html",
          "line": 3789
        },
        {
          "file": "static/admin.html",
          "line": 4533
        },
        {
          "file": "static/admin.html",
          "line": 4610
        },
        {
          "file": "static/admin.html",
          "line": 4631
        },
        {
          "file": "static/index.html",
          "line": 1948
        },
        {
          "file": "static/index.html",
          "line": 2341
        },
        {
          "file": "static/staff-admin.html",
          "line": 3779
        },
        {
          "file": "static/staff-admin.html",
          "line": 3856
        },
        {
          "file": "static/staff-admin.html",
          "line": 3877
        },
        {
          "file": "static/js/home-portal.js",
          "line": 72
        }
      ]
    },
    {
      "id": "notices",
      "name": "班級通知與幹部紀錄",
      "group": "導師班",
      "summary": "檢查發送對象與班級權限，保存通知、群組及幹部紀錄；臨時停課／調課通知可一鍵加入個人行事曆。",
      "routes": [
        {
          "url": "/api/campus/course-changes/classes",
          "methods": [
            "GET"
          ],
          "file": "campus/course_changes.py",
          "line": 169,
          "function": "course_change_classes",
          "tables": [],
          "files": [
            {
              "file": "campus/course_changes.py",
              "line": 169,
              "function": "course_change_classes"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/course-changes",
          "methods": [
            "GET"
          ],
          "file": "campus/course_changes.py",
          "line": 177,
          "function": "my_course_changes",
          "tables": [
            {
              "name": "course_changes",
              "file": "campus/course_changes.py",
              "line": 96,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1327
                },
                {
                  "file": "init_db.py",
                  "line": 973
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/course_changes.py",
              "line": 177,
              "function": "my_course_changes"
            },
            {
              "file": "campus/course_changes.py",
              "line": 140,
              "function": "summary"
            },
            {
              "file": "campus/course_changes.py",
              "line": 135,
              "function": "_when"
            },
            {
              "file": "campus/course_changes.py",
              "line": 149,
              "function": "calendar_entries"
            },
            {
              "file": "campus/course_changes.py",
              "line": 124,
              "function": "changes_for_student"
            },
            {
              "file": "campus/course_changes.py",
              "line": 94,
              "function": "all_changes"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/course_changes.py",
              "line": 86,
              "function": "_decode"
            },
            {
              "file": "campus/course_changes.py",
              "line": 53,
              "function": "use_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/course_changes.py",
              "line": 117,
              "function": "_my_courses"
            }
          ],
          "storage": [
            "data/campus_store.json → course_changes"
          ]
        },
        {
          "url": "/api/campus/course-changes/<int:change_id>/calendar",
          "methods": [
            "POST"
          ],
          "file": "campus/course_changes.py",
          "line": 198,
          "function": "add_change_to_calendar",
          "tables": [
            {
              "name": "course_changes",
              "file": "campus/course_changes.py",
              "line": 96,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1327
                },
                {
                  "file": "init_db.py",
                  "line": 973
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/course_changes.py",
              "line": 198,
              "function": "add_change_to_calendar"
            },
            {
              "file": "campus/course_changes.py",
              "line": 124,
              "function": "changes_for_student"
            },
            {
              "file": "campus/course_changes.py",
              "line": 94,
              "function": "all_changes"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/course_changes.py",
              "line": 86,
              "function": "_decode"
            },
            {
              "file": "campus/course_changes.py",
              "line": 53,
              "function": "use_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/course_changes.py",
              "line": 117,
              "function": "_my_courses"
            },
            {
              "file": "campus/course_changes.py",
              "line": 149,
              "function": "calendar_entries"
            },
            {
              "file": "campus/course_changes.py",
              "line": 140,
              "function": "summary"
            },
            {
              "file": "campus/course_changes.py",
              "line": 135,
              "function": "_when"
            }
          ],
          "storage": [
            "data/campus_store.json → course_changes"
          ]
        },
        {
          "url": "/api/campus/course-changes",
          "methods": [
            "POST"
          ],
          "file": "campus/course_changes.py",
          "line": 238,
          "function": "create_course_change",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "course_changes",
              "file": "campus/course_changes.py",
              "line": 102,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1327
                },
                {
                  "file": "init_db.py",
                  "line": 973
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/course_changes.py",
              "line": 238,
              "function": "create_course_change"
            },
            {
              "file": "campus/course_changes.py",
              "line": 140,
              "function": "summary"
            },
            {
              "file": "campus/course_changes.py",
              "line": 135,
              "function": "_when"
            },
            {
              "file": "campus/course_changes.py",
              "line": 226,
              "function": "_valid_periods"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/course_changes.py",
              "line": 100,
              "function": "insert_change"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/course_changes.py",
              "line": 53,
              "function": "use_db"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "campus/course_changes.py",
              "line": 216,
              "function": "_valid_day"
            }
          ],
          "storage": [
            "data/campus_store.json → course_changes"
          ]
        },
        {
          "url": "/api/campus/notices",
          "methods": [
            "POST"
          ],
          "file": "campus/messaging.py",
          "line": 384,
          "function": "send_notice",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "class_notices",
              "file": "campus/messaging.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1040
                },
                {
                  "file": "init_db.py",
                  "line": 905
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 197,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 79,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 95,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_notices",
              "file": "campus/messaging.py",
              "line": 103,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1040
                },
                {
                  "file": "init_db.py",
                  "line": 905
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/messaging.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 99,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 111,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 119,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 120,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/messaging.py",
              "line": 384,
              "function": "send_notice"
            },
            {
              "file": "campus/messaging.py",
              "line": 281,
              "function": "can_manage"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/messaging.py",
              "line": 184,
              "function": "add_notice"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/messaging.py",
              "line": 77,
              "function": "use_db"
            },
            {
              "file": "campus/messaging.py",
              "line": 87,
              "function": "_import_into_db"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "campus/messaging.py",
              "line": 59,
              "function": "seed_classes"
            },
            {
              "file": "campus/messaging.py",
              "line": 135,
              "function": "member_ids"
            },
            {
              "file": "campus/messaging.py",
              "line": 130,
              "function": "roster_ids"
            },
            {
              "file": "campus/messaging.py",
              "line": 126,
              "function": "find_class"
            },
            {
              "file": "campus/messaging.py",
              "line": 116,
              "function": "all_classes"
            },
            {
              "file": "campus/messaging.py",
              "line": 67,
              "function": "_fmt_time"
            }
          ],
          "storage": [
            "data/campus_store.json → classes",
            "data/campus_store.json → notices"
          ]
        },
        {
          "url": "/api/campus/notices/sent",
          "methods": [
            "GET"
          ],
          "file": "campus/messaging.py",
          "line": 426,
          "function": "sent",
          "tables": [
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 228,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 237,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            },
            {
              "name": "class_notices",
              "file": "campus/messaging.py",
              "line": 231,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1040
                },
                {
                  "file": "init_db.py",
                  "line": 905
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 79,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 95,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_notices",
              "file": "campus/messaging.py",
              "line": 103,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1040
                },
                {
                  "file": "init_db.py",
                  "line": 905
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/messaging.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 99,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 111,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            },
            {
              "name": "users",
              "file": "campus/messaging.py",
              "line": 209,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/messaging.py",
              "line": 426,
              "function": "sent"
            },
            {
              "file": "campus/messaging.py",
              "line": 214,
              "function": "load_notices"
            },
            {
              "file": "campus/messaging.py",
              "line": 221,
              "function": "_load_notices"
            },
            {
              "file": "campus/messaging.py",
              "line": 67,
              "function": "_fmt_time"
            },
            {
              "file": "campus/messaging.py",
              "line": 250,
              "function": "_target_fields"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/messaging.py",
              "line": 77,
              "function": "use_db"
            },
            {
              "file": "campus/messaging.py",
              "line": 87,
              "function": "_import_into_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/messaging.py",
              "line": 59,
              "function": "seed_classes"
            },
            {
              "file": "campus/messaging.py",
              "line": 207,
              "function": "staff_names"
            },
            {
              "file": "campus/messaging.py",
              "line": 55,
              "function": "student_names"
            }
          ],
          "storage": [
            "data/campus_store.json → notices"
          ]
        },
        {
          "url": "/api/campus/notices/inbox",
          "methods": [
            "GET"
          ],
          "file": "campus/messaging.py",
          "line": 441,
          "function": "inbox",
          "tables": [
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 228,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 237,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            },
            {
              "name": "class_notices",
              "file": "campus/messaging.py",
              "line": 231,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1040
                },
                {
                  "file": "init_db.py",
                  "line": 905
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 79,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 95,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_notices",
              "file": "campus/messaging.py",
              "line": 103,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1040
                },
                {
                  "file": "init_db.py",
                  "line": 905
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/messaging.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 99,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 111,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            },
            {
              "name": "users",
              "file": "campus/messaging.py",
              "line": 209,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/messaging.py",
              "line": 441,
              "function": "inbox"
            },
            {
              "file": "campus/messaging.py",
              "line": 214,
              "function": "load_notices"
            },
            {
              "file": "campus/messaging.py",
              "line": 221,
              "function": "_load_notices"
            },
            {
              "file": "campus/messaging.py",
              "line": 67,
              "function": "_fmt_time"
            },
            {
              "file": "campus/messaging.py",
              "line": 250,
              "function": "_target_fields"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/messaging.py",
              "line": 77,
              "function": "use_db"
            },
            {
              "file": "campus/messaging.py",
              "line": 87,
              "function": "_import_into_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/messaging.py",
              "line": 59,
              "function": "seed_classes"
            },
            {
              "file": "campus/messaging.py",
              "line": 207,
              "function": "staff_names"
            }
          ],
          "storage": [
            "data/campus_store.json → notices"
          ]
        },
        {
          "url": "/api/campus/notices/<int:notice_id>/read",
          "methods": [
            "POST"
          ],
          "file": "campus/messaging.py",
          "line": 451,
          "function": "mark_read",
          "tables": [
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 259,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 264,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 79,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 95,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_notices",
              "file": "campus/messaging.py",
              "line": 103,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1040
                },
                {
                  "file": "init_db.py",
                  "line": 905
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/messaging.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 99,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 111,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/messaging.py",
              "line": 451,
              "function": "mark_read"
            },
            {
              "file": "campus/messaging.py",
              "line": 255,
              "function": "mark_notice_read"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "campus/messaging.py",
              "line": 77,
              "function": "use_db"
            },
            {
              "file": "campus/messaging.py",
              "line": 87,
              "function": "_import_into_db"
            },
            {
              "file": "campus/messaging.py",
              "line": 59,
              "function": "seed_classes"
            }
          ],
          "storage": [
            "data/campus_store.json → notices"
          ]
        },
        {
          "url": "/api/campus/notices/<int:notice_id>/reply",
          "methods": [
            "POST"
          ],
          "file": "campus/messaging.py",
          "line": 701,
          "function": "reply_notice",
          "tables": [
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 714,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 228,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 237,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            },
            {
              "name": "class_notices",
              "file": "campus/messaging.py",
              "line": 231,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1040
                },
                {
                  "file": "init_db.py",
                  "line": 905
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 79,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 95,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_notices",
              "file": "campus/messaging.py",
              "line": 103,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1040
                },
                {
                  "file": "init_db.py",
                  "line": 905
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/messaging.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 99,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 111,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            },
            {
              "name": "users",
              "file": "campus/messaging.py",
              "line": 209,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/messaging.py",
              "line": 701,
              "function": "reply_notice"
            },
            {
              "file": "campus/messaging.py",
              "line": 214,
              "function": "load_notices"
            },
            {
              "file": "campus/messaging.py",
              "line": 221,
              "function": "_load_notices"
            },
            {
              "file": "campus/messaging.py",
              "line": 67,
              "function": "_fmt_time"
            },
            {
              "file": "campus/messaging.py",
              "line": 250,
              "function": "_target_fields"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/messaging.py",
              "line": 77,
              "function": "use_db"
            },
            {
              "file": "campus/messaging.py",
              "line": 87,
              "function": "_import_into_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/messaging.py",
              "line": 59,
              "function": "seed_classes"
            },
            {
              "file": "campus/messaging.py",
              "line": 207,
              "function": "staff_names"
            }
          ],
          "storage": [
            "data/campus_store.json → notices"
          ]
        },
        {
          "url": "/api/campus/notices/<int:notice_id>/remind",
          "methods": [
            "POST"
          ],
          "file": "campus/messaging.py",
          "line": 727,
          "function": "remind_notice",
          "tables": [
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 228,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 237,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            },
            {
              "name": "class_notices",
              "file": "campus/messaging.py",
              "line": 231,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1040
                },
                {
                  "file": "init_db.py",
                  "line": 905
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 79,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 95,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_notices",
              "file": "campus/messaging.py",
              "line": 103,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1040
                },
                {
                  "file": "init_db.py",
                  "line": 905
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/messaging.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 99,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 111,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            },
            {
              "name": "users",
              "file": "campus/messaging.py",
              "line": 209,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "class_notices",
              "file": "campus/messaging.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1040
                },
                {
                  "file": "init_db.py",
                  "line": 905
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 197,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/messaging.py",
              "line": 727,
              "function": "remind_notice"
            },
            {
              "file": "campus/messaging.py",
              "line": 214,
              "function": "load_notices"
            },
            {
              "file": "campus/messaging.py",
              "line": 221,
              "function": "_load_notices"
            },
            {
              "file": "campus/messaging.py",
              "line": 67,
              "function": "_fmt_time"
            },
            {
              "file": "campus/messaging.py",
              "line": 250,
              "function": "_target_fields"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/messaging.py",
              "line": 77,
              "function": "use_db"
            },
            {
              "file": "campus/messaging.py",
              "line": 87,
              "function": "_import_into_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/messaging.py",
              "line": 59,
              "function": "seed_classes"
            },
            {
              "file": "campus/messaging.py",
              "line": 207,
              "function": "staff_names"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/messaging.py",
              "line": 184,
              "function": "add_notice"
            }
          ],
          "storage": [
            "data/campus_store.json → notices"
          ]
        },
        {
          "url": "/api/campus/records/cadres",
          "methods": [
            "GET"
          ],
          "file": "campus/records.py",
          "line": 141,
          "function": "class_cadres",
          "tables": [
            {
              "name": "student_records",
              "file": "campus/records.py",
              "line": 69,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3420
                },
                {
                  "file": "init_db.py",
                  "line": 1030
                }
              ]
            },
            {
              "name": "student_records",
              "file": "campus/records.py",
              "line": 54,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3420
                },
                {
                  "file": "init_db.py",
                  "line": 1030
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/records.py",
              "line": 141,
              "function": "class_cadres"
            },
            {
              "file": "campus/records.py",
              "line": 61,
              "function": "load_records"
            },
            {
              "file": "campus/records.py",
              "line": 57,
              "function": "_json_items"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/records.py",
              "line": 53,
              "function": "use_db"
            },
            {
              "file": "campus/records.py",
              "line": 31,
              "function": "current_semester"
            }
          ],
          "storage": [
            "data/campus_store.json → student_records"
          ]
        },
        {
          "url": "/api/campus/records/cadres",
          "methods": [
            "POST"
          ],
          "file": "campus/records.py",
          "line": 159,
          "function": "set_cadre",
          "tables": [
            {
              "name": "student_records",
              "file": "campus/records.py",
              "line": 69,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3420
                },
                {
                  "file": "init_db.py",
                  "line": 1030
                }
              ]
            },
            {
              "name": "student_records",
              "file": "campus/records.py",
              "line": 54,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3420
                },
                {
                  "file": "init_db.py",
                  "line": 1030
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "student_records",
              "file": "campus/records.py",
              "line": 102,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3420
                },
                {
                  "file": "init_db.py",
                  "line": 1030
                }
              ]
            },
            {
              "name": "student_records",
              "file": "campus/records.py",
              "line": 82,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3420
                },
                {
                  "file": "init_db.py",
                  "line": 1030
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/records.py",
              "line": 159,
              "function": "set_cadre"
            },
            {
              "file": "campus/records.py",
              "line": 61,
              "function": "load_records"
            },
            {
              "file": "campus/records.py",
              "line": 57,
              "function": "_json_items"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/records.py",
              "line": 53,
              "function": "use_db"
            },
            {
              "file": "campus/records.py",
              "line": 131,
              "function": "_audit"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/records.py",
              "line": 100,
              "function": "delete_record"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/records.py",
              "line": 77,
              "function": "add_cadre"
            },
            {
              "file": "campus/records.py",
              "line": 31,
              "function": "current_semester"
            }
          ],
          "storage": [
            "data/campus_store.json → student_records"
          ]
        },
        {
          "url": "/api/campus/records/<int:record_id>",
          "methods": [
            "DELETE"
          ],
          "file": "campus/records.py",
          "line": 191,
          "function": "remove_cadre",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "student_records",
              "file": "campus/records.py",
              "line": 102,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3420
                },
                {
                  "file": "init_db.py",
                  "line": 1030
                }
              ]
            },
            {
              "name": "student_records",
              "file": "campus/records.py",
              "line": 54,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3420
                },
                {
                  "file": "init_db.py",
                  "line": 1030
                }
              ]
            },
            {
              "name": "student_records",
              "file": "campus/records.py",
              "line": 95,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3420
                },
                {
                  "file": "init_db.py",
                  "line": 1030
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/records.py",
              "line": 191,
              "function": "remove_cadre"
            },
            {
              "file": "campus/records.py",
              "line": 131,
              "function": "_audit"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/records.py",
              "line": 100,
              "function": "delete_record"
            },
            {
              "file": "campus/records.py",
              "line": 57,
              "function": "_json_items"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/records.py",
              "line": 53,
              "function": "use_db"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "campus/records.py",
              "line": 93,
              "function": "find_record"
            }
          ],
          "storage": [
            "data/campus_store.json → student_records"
          ]
        },
        {
          "url": "/api/campus/records/mine",
          "methods": [
            "GET"
          ],
          "file": "campus/records.py",
          "line": 204,
          "function": "my_records",
          "tables": [
            {
              "name": "student_records",
              "file": "campus/records.py",
              "line": 69,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3420
                },
                {
                  "file": "init_db.py",
                  "line": 1030
                }
              ]
            },
            {
              "name": "student_records",
              "file": "campus/records.py",
              "line": 54,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3420
                },
                {
                  "file": "init_db.py",
                  "line": 1030
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/records.py",
              "line": 204,
              "function": "my_records"
            },
            {
              "file": "campus/records.py",
              "line": 126,
              "function": "profile"
            },
            {
              "file": "campus/records.py",
              "line": 110,
              "function": "summarize"
            },
            {
              "file": "campus/records.py",
              "line": 61,
              "function": "load_records"
            },
            {
              "file": "campus/records.py",
              "line": 57,
              "function": "_json_items"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/records.py",
              "line": 53,
              "function": "use_db"
            }
          ],
          "storage": [
            "data/campus_store.json → student_records"
          ]
        }
      ],
      "frontend": [
        {
          "file": "static/js/campus-features.js",
          "line": 593
        },
        {
          "file": "static/js/campus-features.js",
          "line": 597
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1024
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1130
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1373
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1379
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1415
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1417
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1424
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1591
        },
        {
          "file": "static/js/campus-life.js",
          "line": 882
        },
        {
          "file": "static/js/campus-life.js",
          "line": 883
        },
        {
          "file": "static/js/campus-life.js",
          "line": 912
        },
        {
          "file": "static/js/campus-life.js",
          "line": 913
        },
        {
          "file": "static/js/campus-life.js",
          "line": 1011
        },
        {
          "file": "static/js/campus-life.js",
          "line": 1020
        },
        {
          "file": "static/js/campus-life.js",
          "line": 1044
        },
        {
          "file": "static/js/campus-life.js",
          "line": 1105
        },
        {
          "file": "static/js/campus-life.js",
          "line": 1682
        },
        {
          "file": "static/js/campus-life.js",
          "line": 1730
        },
        {
          "file": "static/js/campus-life.js",
          "line": 1738
        },
        {
          "file": "static/js/campus-shell.js",
          "line": 566
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 739
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 770
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 782
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 817
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 946
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 990
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 1007
        }
      ]
    },
    {
      "id": "privacy",
      "name": "個人偏好、授權與聯絡資料",
      "group": "系統",
      "summary": "依帳號讀取或更新科系偏好、資料授權及緊急聯絡資料。",
      "routes": [
        {
          "url": "/api/student/privacy-consent",
          "methods": [
            "GET",
            "POST"
          ],
          "file": "app.py",
          "line": 3075,
          "function": "manage_privacy_consent",
          "tables": [
            {
              "name": "student_privacy_settings",
              "file": "app.py",
              "line": 3096,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3397
                },
                {
                  "file": "init_db.py",
                  "line": 303
                }
              ]
            },
            {
              "name": "student_privacy_settings",
              "file": "app.py",
              "line": 3065,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3397
                },
                {
                  "file": "init_db.py",
                  "line": 303
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 3075,
              "function": "manage_privacy_consent"
            },
            {
              "file": "app.py",
              "line": 3062,
              "function": "load_privacy_settings"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 2190,
              "function": "current_student_id"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/student/emergency-contact",
          "methods": [
            "GET",
            "PUT"
          ],
          "file": "app.py",
          "line": 3113,
          "function": "manage_emergency_contact",
          "tables": [
            {
              "name": "students",
              "file": "app.py",
              "line": 3134,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 3127,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 3113,
              "function": "manage_emergency_contact"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 2190,
              "function": "current_student_id"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/departments",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 3712,
          "function": "list_departments_with_intro",
          "tables": [
            {
              "name": "departments",
              "file": "app.py",
              "line": 3714,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 3712,
              "function": "list_departments_with_intro"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/me/preferences",
          "methods": [
            "GET",
            "PUT"
          ],
          "file": "preferences/__init__.py",
          "line": 93,
          "function": "preferences",
          "tables": [
            {
              "name": "user_preferences",
              "file": "preferences/__init__.py",
              "line": 112,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3878
                },
                {
                  "file": "init_db.py",
                  "line": 683
                }
              ]
            },
            {
              "name": "students",
              "file": "preferences/__init__.py",
              "line": 45,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "user_preferences",
              "file": "preferences/__init__.py",
              "line": 60,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3878
                },
                {
                  "file": "init_db.py",
                  "line": 683
                }
              ]
            },
            {
              "name": "departments",
              "file": "preferences/__init__.py",
              "line": 32,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            }
          ],
          "files": [
            {
              "file": "preferences/__init__.py",
              "line": 93,
              "function": "preferences"
            },
            {
              "file": "preferences/__init__.py",
              "line": 36,
              "function": "_has_account"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "preferences/__init__.py",
              "line": 70,
              "function": "current_preference"
            },
            {
              "file": "preferences/__init__.py",
              "line": 41,
              "function": "official_dept_id"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "preferences/__init__.py",
              "line": 56,
              "function": "_saved_preference"
            },
            {
              "file": "preferences/__init__.py",
              "line": 31,
              "function": "list_departments"
            }
          ],
          "storage": []
        }
      ],
      "frontend": [
        {
          "file": "static/index.html",
          "line": 4594
        },
        {
          "file": "static/index.html",
          "line": 4603
        },
        {
          "file": "static/index.html",
          "line": 4618
        },
        {
          "file": "static/js/campus-shell.js",
          "line": 794
        }
      ]
    },
    {
      "id": "anniversary",
      "name": "校慶活動與祝福",
      "group": "校園生活",
      "summary": "查詢活動與祝福內容，由管理端維護與審核。",
      "routes": [
        {
          "url": "/api/anniversary/marquee",
          "methods": [
            "GET"
          ],
          "file": "anniversary/__init__.py",
          "line": 125,
          "function": "get_marquee",
          "tables": [
            {
              "name": "anniversary_events",
              "file": "anniversary/__init__.py",
              "line": 72,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 165
                },
                {
                  "file": "init_db.py",
                  "line": 821
                }
              ]
            },
            {
              "name": "anniversary_wishes",
              "file": "anniversary/__init__.py",
              "line": 81,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 190
                },
                {
                  "file": "init_db.py",
                  "line": 837
                }
              ]
            }
          ],
          "files": [
            {
              "file": "anniversary/__init__.py",
              "line": 125,
              "function": "get_marquee"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 71,
              "function": "load_events"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 64,
              "function": "_serialize"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 78,
              "function": "load_wishes"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/anniversary/wishes",
          "methods": [
            "POST"
          ],
          "file": "anniversary/__init__.py",
          "line": 155,
          "function": "post_wish",
          "tables": [
            {
              "name": "anniversary_events",
              "file": "anniversary/__init__.py",
              "line": 72,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 165
                },
                {
                  "file": "init_db.py",
                  "line": 821
                }
              ]
            },
            {
              "name": "anniversary_wishes",
              "file": "anniversary/__init__.py",
              "line": 94,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 190
                },
                {
                  "file": "init_db.py",
                  "line": 837
                }
              ]
            }
          ],
          "files": [
            {
              "file": "anniversary/__init__.py",
              "line": 155,
              "function": "post_wish"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 52,
              "function": "_error"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 71,
              "function": "load_events"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 64,
              "function": "_serialize"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 92,
              "function": "add_wish"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 110,
              "function": "_too_many_posts"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/anniversary",
          "methods": [
            "GET"
          ],
          "file": "anniversary/__init__.py",
          "line": 181,
          "function": "admin_overview",
          "tables": [
            {
              "name": "anniversary_wishes",
              "file": "anniversary/__init__.py",
              "line": 81,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 190
                },
                {
                  "file": "init_db.py",
                  "line": 837
                }
              ]
            },
            {
              "name": "anniversary_events",
              "file": "anniversary/__init__.py",
              "line": 72,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 165
                },
                {
                  "file": "init_db.py",
                  "line": 821
                }
              ]
            }
          ],
          "files": [
            {
              "file": "anniversary/__init__.py",
              "line": 181,
              "function": "admin_overview"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 52,
              "function": "_error"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 78,
              "function": "load_wishes"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 64,
              "function": "_serialize"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 71,
              "function": "load_events"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 56,
              "function": "_require_admin"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/anniversary/events",
          "methods": [
            "POST"
          ],
          "file": "anniversary/__init__.py",
          "line": 234,
          "function": "create_event",
          "tables": [
            {
              "name": "anniversary_events",
              "file": "anniversary/__init__.py",
              "line": 242,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 165
                },
                {
                  "file": "init_db.py",
                  "line": 821
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "anniversary/__init__.py",
              "line": 234,
              "function": "create_event"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 52,
              "function": "_error"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 205,
              "function": "_parse_event"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 56,
              "function": "_require_admin"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/anniversary/events/<int:event_id>",
          "methods": [
            "PUT",
            "DELETE"
          ],
          "file": "anniversary/__init__.py",
          "line": 254,
          "function": "update_event",
          "tables": [
            {
              "name": "anniversary_events",
              "file": "anniversary/__init__.py",
              "line": 273,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 165
                },
                {
                  "file": "init_db.py",
                  "line": 821
                }
              ]
            },
            {
              "name": "anniversary_events",
              "file": "anniversary/__init__.py",
              "line": 263,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 165
                },
                {
                  "file": "init_db.py",
                  "line": 821
                }
              ]
            },
            {
              "name": "anniversary_events",
              "file": "anniversary/__init__.py",
              "line": 72,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 165
                },
                {
                  "file": "init_db.py",
                  "line": 821
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "anniversary/__init__.py",
              "line": 254,
              "function": "update_event"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 71,
              "function": "load_events"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 64,
              "function": "_serialize"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 52,
              "function": "_error"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 205,
              "function": "_parse_event"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 56,
              "function": "_require_admin"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/anniversary/wishes/<int:wish_id>",
          "methods": [
            "PUT",
            "DELETE"
          ],
          "file": "anniversary/__init__.py",
          "line": 283,
          "function": "moderate_wish",
          "tables": [
            {
              "name": "anniversary_wishes",
              "file": "anniversary/__init__.py",
              "line": 300,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 190
                },
                {
                  "file": "init_db.py",
                  "line": 837
                }
              ]
            },
            {
              "name": "anniversary_wishes",
              "file": "anniversary/__init__.py",
              "line": 292,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 190
                },
                {
                  "file": "init_db.py",
                  "line": 837
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "anniversary_wishes",
              "file": "anniversary/__init__.py",
              "line": 104,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 190
                },
                {
                  "file": "init_db.py",
                  "line": 837
                }
              ]
            }
          ],
          "files": [
            {
              "file": "anniversary/__init__.py",
              "line": 283,
              "function": "moderate_wish"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 52,
              "function": "_error"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 103,
              "function": "find_wish"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 64,
              "function": "_serialize"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "anniversary/__init__.py",
              "line": 56,
              "function": "_require_admin"
            }
          ],
          "storage": []
        }
      ],
      "frontend": [
        {
          "file": "static/admin-core.html",
          "line": 3223
        },
        {
          "file": "static/admin-core.html",
          "line": 3280
        },
        {
          "file": "static/admin-core.html",
          "line": 3292
        },
        {
          "file": "static/admin-core.html",
          "line": 3326
        },
        {
          "file": "static/admin.html",
          "line": 3999
        },
        {
          "file": "static/admin.html",
          "line": 4071
        },
        {
          "file": "static/admin.html",
          "line": 4084
        },
        {
          "file": "static/admin.html",
          "line": 4118
        },
        {
          "file": "static/staff-admin.html",
          "line": 3461
        },
        {
          "file": "static/staff-admin.html",
          "line": 3533
        },
        {
          "file": "static/staff-admin.html",
          "line": 3546
        },
        {
          "file": "static/staff-admin.html",
          "line": 3580
        },
        {
          "file": "static/js/anniversary.js",
          "line": 1
        },
        {
          "file": "static/js/anniversary.js",
          "line": 70
        },
        {
          "file": "static/js/anniversary.js",
          "line": 180
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 69
        }
      ]
    },
    {
      "id": "visits",
      "name": "訪客預約與參訪",
      "group": "校園生活",
      "summary": "查詢可預約時段，建立或取消參訪紀錄。",
      "routes": [
        {
          "url": "/api/campus/visits/slots",
          "methods": [
            "GET"
          ],
          "file": "campus/visits.py",
          "line": 30,
          "function": "slots",
          "tables": [],
          "files": [
            {
              "file": "campus/visits.py",
              "line": 30,
              "function": "slots"
            },
            {
              "file": "campus/visits.py",
              "line": 25,
              "function": "bookings"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/visits",
          "methods": [
            "GET",
            "POST"
          ],
          "file": "campus/visits.py",
          "line": 45,
          "function": "visits_route",
          "tables": [],
          "files": [
            {
              "file": "campus/visits.py",
              "line": 45,
              "function": "visits_route"
            },
            {
              "file": "campus/visits.py",
              "line": 25,
              "function": "bookings"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/visits/<int:visit_id>",
          "methods": [
            "POST"
          ],
          "file": "campus/visits.py",
          "line": 104,
          "function": "update_visit",
          "tables": [],
          "files": [
            {
              "file": "campus/visits.py",
              "line": 104,
              "function": "update_visit"
            },
            {
              "file": "campus/visits.py",
              "line": 25,
              "function": "bookings"
            }
          ],
          "storage": []
        }
      ],
      "frontend": [
        {
          "file": "static/admin-core.html",
          "line": 2734
        },
        {
          "file": "static/admin-core.html",
          "line": 2751
        },
        {
          "file": "static/admin.html",
          "line": 3376
        },
        {
          "file": "static/admin.html",
          "line": 3393
        },
        {
          "file": "static/staff-admin.html",
          "line": 2828
        },
        {
          "file": "static/staff-admin.html",
          "line": 2845
        },
        {
          "file": "static/js/campus-shell.js",
          "line": 852
        },
        {
          "file": "static/js/campus-shell.js",
          "line": 873
        },
        {
          "file": "static/js/campus-shell.js",
          "line": 889
        },
        {
          "file": "static/js/campus-shell.js",
          "line": 897
        }
      ]
    },
    {
      "id": "affairs",
      "name": "校務送件與獎學金資料",
      "group": "校務",
      "summary": "查詢申辦資料、檢查送件內容並保存申請。",
      "routes": [
        {
          "url": "/api/campus/affairs/mine",
          "methods": [
            "GET"
          ],
          "file": "campus/services.py",
          "line": 474,
          "function": "affairs_mine",
          "tables": [],
          "files": [
            {
              "file": "campus/services.py",
              "line": 474,
              "function": "affairs_mine"
            },
            {
              "file": "campus/services.py",
              "line": 463,
              "function": "project_status"
            },
            {
              "file": "campus/services.py",
              "line": 427,
              "function": "affairs_submissions"
            }
          ],
          "storage": [
            "data/campus_store.json → affairs_submissions"
          ]
        },
        {
          "url": "/api/campus/affairs/check",
          "methods": [
            "POST"
          ],
          "file": "campus/services.py",
          "line": 483,
          "function": "affairs_check",
          "tables": [],
          "files": [
            {
              "file": "campus/services.py",
              "line": 483,
              "function": "affairs_check"
            },
            {
              "file": "campus/services.py",
              "line": 431,
              "function": "check_form"
            },
            {
              "file": "campus/services.py",
              "line": 427,
              "function": "affairs_submissions"
            }
          ],
          "storage": [
            "data/campus_store.json → affairs_submissions"
          ]
        },
        {
          "url": "/api/campus/affairs/submit",
          "methods": [
            "POST"
          ],
          "file": "campus/services.py",
          "line": 496,
          "function": "affairs_submit",
          "tables": [],
          "files": [
            {
              "file": "campus/services.py",
              "line": 496,
              "function": "affairs_submit"
            },
            {
              "file": "app.py",
              "line": 121,
              "function": "save_uploaded_file"
            },
            {
              "file": "app.py",
              "line": 118,
              "function": "allowed_file"
            },
            {
              "file": "campus/services.py",
              "line": 427,
              "function": "affairs_submissions"
            },
            {
              "file": "campus/services.py",
              "line": 431,
              "function": "check_form"
            }
          ],
          "storage": [
            "data/campus_store.json → affairs_submissions"
          ]
        },
        {
          "url": "/api/campus/scholarships",
          "methods": [
            "GET"
          ],
          "file": "campus/services.py",
          "line": 618,
          "function": "scholarships",
          "tables": [
            {
              "name": "student_credits",
              "file": "app.py",
              "line": 2182,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2454
                },
                {
                  "file": "init_db.py",
                  "line": 104
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/services.py",
              "line": 618,
              "function": "scholarships"
            },
            {
              "file": "campus/services.py",
              "line": 598,
              "function": "scholarship_items"
            },
            {
              "file": "campus/services.py",
              "line": 588,
              "function": "favorite_scholarships"
            },
            {
              "file": "campus/services.py",
              "line": 594,
              "function": "scholarship_checks"
            },
            {
              "file": "campus/services.py",
              "line": 562,
              "function": "auto_answers"
            },
            {
              "file": "app.py",
              "line": 2179,
              "function": "load_student_credits"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            }
          ],
          "storage": [
            "data/campus_store.json → scholarship_checks",
            "data/campus_store.json → scholarship_favs"
          ]
        },
        {
          "url": "/api/campus/scholarships/<sch_id>/checks",
          "methods": [
            "PUT"
          ],
          "file": "campus/services.py",
          "line": 626,
          "function": "save_scholarship_checks",
          "tables": [],
          "files": [
            {
              "file": "campus/services.py",
              "line": 626,
              "function": "save_scholarship_checks"
            }
          ],
          "storage": [
            "data/campus_store.json → scholarship_checks"
          ]
        },
        {
          "url": "/api/campus/scholarships/<sch_id>/favorite",
          "methods": [
            "POST"
          ],
          "file": "campus/services.py",
          "line": 646,
          "function": "toggle_scholarship_favorite",
          "tables": [],
          "files": [
            {
              "file": "campus/services.py",
              "line": 646,
              "function": "toggle_scholarship_favorite"
            },
            {
              "file": "campus/services.py",
              "line": 588,
              "function": "favorite_scholarships"
            }
          ],
          "storage": [
            "data/campus_store.json → scholarship_favs"
          ]
        }
      ],
      "frontend": [
        {
          "file": "static/index.html",
          "line": 3781
        },
        {
          "file": "static/js/campus-features.js",
          "line": 738
        },
        {
          "file": "static/js/campus-life.js",
          "line": 162
        },
        {
          "file": "static/js/campus-life.js",
          "line": 217
        },
        {
          "file": "static/js/campus-life.js",
          "line": 246
        },
        {
          "file": "static/js/campus-life.js",
          "line": 448
        },
        {
          "file": "static/js/campus-life.js",
          "line": 495
        },
        {
          "file": "static/js/campus-life.js",
          "line": 508
        }
      ]
    },
    {
      "id": "messages",
      "name": "校園公告、班級與師生聯繫",
      "group": "導師班",
      "summary": "依身分與班級權限讀取公告、管理班級或傳遞訊息；開線上會議並以邀請或邀請碼加入，會中文字討論、出席與會議紀錄依保存期限留存。",
      "routes": [
        {
          "url": "/api/campus/announcements",
          "methods": [
            "GET"
          ],
          "file": "campus/calendar_ext.py",
          "line": 559,
          "function": "list_announcements",
          "tables": [
            {
              "name": "academic_calendar",
              "file": "campus/calendar_ext.py",
              "line": 290,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            },
            {
              "name": "academic_calendar",
              "file": "campus/calendar_ext.py",
              "line": 264,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            },
            {
              "name": "academic_calendar",
              "file": "campus/calendar_ext.py",
              "line": 279,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 30
                },
                {
                  "file": "init_db.py",
                  "line": 421
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 215,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 237,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "assignments",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 258
                },
                {
                  "file": "init_db.py",
                  "line": 546
                }
              ]
            },
            {
              "name": "assignment_submissions",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 287
                },
                {
                  "file": "init_db.py",
                  "line": 561
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 192,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 234,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 273,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 287,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 301,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 315,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 324,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 332,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/calendar_ext.py",
              "line": 559,
              "function": "list_announcements"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 285,
              "function": "list_my_events"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 263,
              "function": "_events_db"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 277,
              "function": "_insert_event"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 4584,
              "function": "get_dashboard_source"
            },
            {
              "file": "dashboard/sources.py",
              "line": 63,
              "function": "PersonalScheduleSnapshotSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 178,
              "function": "MySQLDashboardSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 81,
              "function": "_fmt"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 543,
              "function": "guess_announcement_date"
            },
            {
              "file": "campus/calendar_ext.py",
              "line": 244,
              "function": "_to_date"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/meetings",
          "methods": [
            "GET"
          ],
          "file": "campus/meetings.py",
          "line": 169,
          "function": "my_meetings",
          "tables": [],
          "files": [
            {
              "file": "campus/meetings.py",
              "line": 169,
              "function": "my_meetings"
            },
            {
              "file": "campus/meetings.py",
              "line": 142,
              "function": "_describe"
            },
            {
              "file": "campus/meetings.py",
              "line": 38,
              "function": "jitsi_config"
            },
            {
              "file": "campus/meetings.py",
              "line": 96,
              "function": "_parse_time"
            },
            {
              "file": "campus/meetings.py",
              "line": 71,
              "function": "invitable_classes"
            },
            {
              "file": "campus/meetings.py",
              "line": 42,
              "function": "share_base"
            },
            {
              "file": "public_portal.py",
              "line": 14,
              "function": "public_site_url"
            },
            {
              "file": "campus/meetings.py",
              "line": 333,
              "function": "purge_expired_logs"
            },
            {
              "file": "campus/meetings.py",
              "line": 316,
              "function": "_end_of"
            },
            {
              "file": "campus/meetings.py",
              "line": 309,
              "function": "add_months"
            },
            {
              "file": "campus/meetings.py",
              "line": 321,
              "function": "log_state"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/meetings/people",
          "methods": [
            "GET"
          ],
          "file": "campus/meetings.py",
          "line": 186,
          "function": "search_people",
          "tables": [
            {
              "name": "users",
              "file": "campus/meetings.py",
              "line": 64,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/meetings.py",
              "line": 186,
              "function": "search_people"
            },
            {
              "file": "campus/meetings.py",
              "line": 60,
              "function": "_people"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/meetings",
          "methods": [
            "POST"
          ],
          "file": "campus/meetings.py",
          "line": 198,
          "function": "create_meeting",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "users",
              "file": "campus/meetings.py",
              "line": 64,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/meetings.py",
              "line": 198,
              "function": "create_meeting"
            },
            {
              "file": "campus/meetings.py",
              "line": 89,
              "function": "_new_code"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/meetings.py",
              "line": 120,
              "function": "_invite"
            },
            {
              "file": "campus/meetings.py",
              "line": 84,
              "function": "class_member_keys"
            },
            {
              "file": "campus/meetings.py",
              "line": 60,
              "function": "_people"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "campus/meetings.py",
              "line": 107,
              "function": "_check_invitees"
            },
            {
              "file": "campus/meetings.py",
              "line": 71,
              "function": "invitable_classes"
            },
            {
              "file": "campus/meetings.py",
              "line": 96,
              "function": "_parse_time"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/meetings/<int:meeting_id>/invite",
          "methods": [
            "POST"
          ],
          "file": "campus/meetings.py",
          "line": 235,
          "function": "invite_more",
          "tables": [
            {
              "name": "users",
              "file": "campus/meetings.py",
              "line": 64,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/meetings.py",
              "line": 235,
              "function": "invite_more"
            },
            {
              "file": "campus/meetings.py",
              "line": 120,
              "function": "_invite"
            },
            {
              "file": "campus/meetings.py",
              "line": 84,
              "function": "class_member_keys"
            },
            {
              "file": "campus/meetings.py",
              "line": 60,
              "function": "_people"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/meetings.py",
              "line": 107,
              "function": "_check_invitees"
            },
            {
              "file": "campus/meetings.py",
              "line": 71,
              "function": "invitable_classes"
            },
            {
              "file": "campus/meetings.py",
              "line": 103,
              "function": "_find"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/meetings/join",
          "methods": [
            "POST"
          ],
          "file": "campus/meetings.py",
          "line": 254,
          "function": "join_by_code",
          "tables": [],
          "files": [
            {
              "file": "campus/meetings.py",
              "line": 254,
              "function": "join_by_code"
            },
            {
              "file": "campus/meetings.py",
              "line": 96,
              "function": "_parse_time"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/meetings/<int:meeting_id>/cancel",
          "methods": [
            "POST"
          ],
          "file": "campus/meetings.py",
          "line": 276,
          "function": "cancel_meeting",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/meetings.py",
              "line": 276,
              "function": "cancel_meeting"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/meetings.py",
              "line": 103,
              "function": "_find"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/meetings/<int:meeting_id>/leave",
          "methods": [
            "POST"
          ],
          "file": "campus/meetings.py",
          "line": 289,
          "function": "leave_meeting",
          "tables": [],
          "files": [
            {
              "file": "campus/meetings.py",
              "line": 289,
              "function": "leave_meeting"
            },
            {
              "file": "campus/meetings.py",
              "line": 103,
              "function": "_find"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/meetings/<int:meeting_id>/enter",
          "methods": [
            "POST"
          ],
          "file": "campus/meetings.py",
          "line": 366,
          "function": "enter_meeting",
          "tables": [],
          "files": [
            {
              "file": "campus/meetings.py",
              "line": 366,
              "function": "enter_meeting"
            },
            {
              "file": "campus/meetings.py",
              "line": 38,
              "function": "jitsi_config"
            },
            {
              "file": "campus/meetings.py",
              "line": 316,
              "function": "_end_of"
            },
            {
              "file": "campus/meetings.py",
              "line": 96,
              "function": "_parse_time"
            },
            {
              "file": "campus/meetings.py",
              "line": 341,
              "function": "_member_meeting"
            },
            {
              "file": "campus/meetings.py",
              "line": 103,
              "function": "_find"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/meetings/<int:meeting_id>/chat",
          "methods": [
            "GET"
          ],
          "file": "campus/meetings.py",
          "line": 383,
          "function": "meeting_chat",
          "tables": [],
          "files": [
            {
              "file": "campus/meetings.py",
              "line": 383,
              "function": "meeting_chat"
            },
            {
              "file": "campus/meetings.py",
              "line": 354,
              "function": "_can_chat"
            },
            {
              "file": "campus/meetings.py",
              "line": 316,
              "function": "_end_of"
            },
            {
              "file": "campus/meetings.py",
              "line": 96,
              "function": "_parse_time"
            },
            {
              "file": "campus/meetings.py",
              "line": 359,
              "function": "_message_out"
            },
            {
              "file": "campus/meetings.py",
              "line": 321,
              "function": "log_state"
            },
            {
              "file": "campus/meetings.py",
              "line": 309,
              "function": "add_months"
            },
            {
              "file": "campus/meetings.py",
              "line": 341,
              "function": "_member_meeting"
            },
            {
              "file": "campus/meetings.py",
              "line": 103,
              "function": "_find"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/meetings/<int:meeting_id>/chat",
          "methods": [
            "POST"
          ],
          "file": "campus/meetings.py",
          "line": 400,
          "function": "post_chat",
          "tables": [],
          "files": [
            {
              "file": "campus/meetings.py",
              "line": 400,
              "function": "post_chat"
            },
            {
              "file": "campus/meetings.py",
              "line": 359,
              "function": "_message_out"
            },
            {
              "file": "campus/meetings.py",
              "line": 354,
              "function": "_can_chat"
            },
            {
              "file": "campus/meetings.py",
              "line": 316,
              "function": "_end_of"
            },
            {
              "file": "campus/meetings.py",
              "line": 96,
              "function": "_parse_time"
            },
            {
              "file": "campus/meetings.py",
              "line": 341,
              "function": "_member_meeting"
            },
            {
              "file": "campus/meetings.py",
              "line": 103,
              "function": "_find"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/meetings/<int:meeting_id>/record",
          "methods": [
            "GET"
          ],
          "file": "campus/meetings.py",
          "line": 442,
          "function": "meeting_record",
          "tables": [],
          "files": [
            {
              "file": "campus/meetings.py",
              "line": 442,
              "function": "meeting_record"
            },
            {
              "file": "campus/meetings.py",
              "line": 416,
              "function": "build_record"
            },
            {
              "file": "campus/meetings.py",
              "line": 359,
              "function": "_message_out"
            },
            {
              "file": "campus/meetings.py",
              "line": 316,
              "function": "_end_of"
            },
            {
              "file": "campus/meetings.py",
              "line": 96,
              "function": "_parse_time"
            },
            {
              "file": "campus/meetings.py",
              "line": 321,
              "function": "log_state"
            },
            {
              "file": "campus/meetings.py",
              "line": 309,
              "function": "add_months"
            },
            {
              "file": "campus/meetings.py",
              "line": 341,
              "function": "_member_meeting"
            },
            {
              "file": "campus/meetings.py",
              "line": 103,
              "function": "_find"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/meetings/<int:meeting_id>/record",
          "methods": [
            "PUT"
          ],
          "file": "campus/meetings.py",
          "line": 451,
          "function": "save_meeting_record",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/meetings.py",
              "line": 451,
              "function": "save_meeting_record"
            },
            {
              "file": "campus/meetings.py",
              "line": 316,
              "function": "_end_of"
            },
            {
              "file": "campus/meetings.py",
              "line": 96,
              "function": "_parse_time"
            },
            {
              "file": "campus/meetings.py",
              "line": 309,
              "function": "add_months"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/meetings.py",
              "line": 321,
              "function": "log_state"
            },
            {
              "file": "campus/meetings.py",
              "line": 341,
              "function": "_member_meeting"
            },
            {
              "file": "campus/meetings.py",
              "line": 103,
              "function": "_find"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/meetings/<int:meeting_id>/record/download",
          "methods": [
            "GET"
          ],
          "file": "campus/meetings.py",
          "line": 505,
          "function": "download_meeting_record",
          "tables": [],
          "files": [
            {
              "file": "campus/meetings.py",
              "line": 505,
              "function": "download_meeting_record"
            },
            {
              "file": "campus/meetings.py",
              "line": 416,
              "function": "build_record"
            },
            {
              "file": "campus/meetings.py",
              "line": 359,
              "function": "_message_out"
            },
            {
              "file": "campus/meetings.py",
              "line": 316,
              "function": "_end_of"
            },
            {
              "file": "campus/meetings.py",
              "line": 96,
              "function": "_parse_time"
            },
            {
              "file": "campus/meetings.py",
              "line": 321,
              "function": "log_state"
            },
            {
              "file": "campus/meetings.py",
              "line": 309,
              "function": "add_months"
            },
            {
              "file": "campus/meetings.py",
              "line": 478,
              "function": "record_text"
            },
            {
              "file": "campus/meetings.py",
              "line": 341,
              "function": "_member_meeting"
            },
            {
              "file": "campus/meetings.py",
              "line": 103,
              "function": "_find"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/classes",
          "methods": [
            "GET"
          ],
          "file": "campus/messaging.py",
          "line": 300,
          "function": "list_classes",
          "tables": [
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 119,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 120,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 79,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 95,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_notices",
              "file": "campus/messaging.py",
              "line": 103,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1040
                },
                {
                  "file": "init_db.py",
                  "line": 905
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/messaging.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 99,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 111,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/messaging.py",
              "line": 300,
              "function": "list_classes"
            },
            {
              "file": "campus/messaging.py",
              "line": 135,
              "function": "member_ids"
            },
            {
              "file": "campus/messaging.py",
              "line": 130,
              "function": "roster_ids"
            },
            {
              "file": "campus/messaging.py",
              "line": 281,
              "function": "can_manage"
            },
            {
              "file": "campus/messaging.py",
              "line": 116,
              "function": "all_classes"
            },
            {
              "file": "campus/messaging.py",
              "line": 67,
              "function": "_fmt_time"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/messaging.py",
              "line": 77,
              "function": "use_db"
            },
            {
              "file": "campus/messaging.py",
              "line": 87,
              "function": "_import_into_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/messaging.py",
              "line": 59,
              "function": "seed_classes"
            },
            {
              "file": "campus/messaging.py",
              "line": 55,
              "function": "student_names"
            }
          ],
          "storage": [
            "data/campus_store.json → classes"
          ]
        },
        {
          "url": "/api/campus/classes",
          "methods": [
            "POST"
          ],
          "file": "campus/messaging.py",
          "line": 316,
          "function": "create_class",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 143,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 119,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 120,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 79,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 95,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_notices",
              "file": "campus/messaging.py",
              "line": 103,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1040
                },
                {
                  "file": "init_db.py",
                  "line": 905
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/messaging.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 99,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 111,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/messaging.py",
              "line": 316,
              "function": "create_class"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/messaging.py",
              "line": 140,
              "function": "add_class"
            },
            {
              "file": "campus/messaging.py",
              "line": 116,
              "function": "all_classes"
            },
            {
              "file": "campus/messaging.py",
              "line": 67,
              "function": "_fmt_time"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "campus/messaging.py",
              "line": 77,
              "function": "use_db"
            },
            {
              "file": "campus/messaging.py",
              "line": 87,
              "function": "_import_into_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/messaging.py",
              "line": 59,
              "function": "seed_classes"
            },
            {
              "file": "campus/messaging.py",
              "line": 126,
              "function": "find_class"
            }
          ],
          "storage": [
            "data/campus_store.json → classes"
          ]
        },
        {
          "url": "/api/campus/classes/password",
          "methods": [
            "POST"
          ],
          "file": "campus/messaging.py",
          "line": 332,
          "function": "reset_password",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 155,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 119,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 120,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 79,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 95,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_notices",
              "file": "campus/messaging.py",
              "line": 103,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1040
                },
                {
                  "file": "init_db.py",
                  "line": 905
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/messaging.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 99,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 111,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/messaging.py",
              "line": 332,
              "function": "reset_password"
            },
            {
              "file": "campus/messaging.py",
              "line": 281,
              "function": "can_manage"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/messaging.py",
              "line": 153,
              "function": "set_class_password"
            },
            {
              "file": "campus/messaging.py",
              "line": 126,
              "function": "find_class"
            },
            {
              "file": "campus/messaging.py",
              "line": 116,
              "function": "all_classes"
            },
            {
              "file": "campus/messaging.py",
              "line": 67,
              "function": "_fmt_time"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "campus/messaging.py",
              "line": 77,
              "function": "use_db"
            },
            {
              "file": "campus/messaging.py",
              "line": 87,
              "function": "_import_into_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/messaging.py",
              "line": 59,
              "function": "seed_classes"
            }
          ],
          "storage": [
            "data/campus_store.json → classes"
          ]
        },
        {
          "url": "/api/campus/classes/join",
          "methods": [
            "POST"
          ],
          "file": "campus/messaging.py",
          "line": 353,
          "function": "join_class",
          "tables": [
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 164,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 119,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 120,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 79,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 95,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_notices",
              "file": "campus/messaging.py",
              "line": 103,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1040
                },
                {
                  "file": "init_db.py",
                  "line": 905
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/messaging.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 99,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 111,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/messaging.py",
              "line": 353,
              "function": "join_class"
            },
            {
              "file": "campus/messaging.py",
              "line": 162,
              "function": "add_member"
            },
            {
              "file": "campus/messaging.py",
              "line": 126,
              "function": "find_class"
            },
            {
              "file": "campus/messaging.py",
              "line": 116,
              "function": "all_classes"
            },
            {
              "file": "campus/messaging.py",
              "line": 67,
              "function": "_fmt_time"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/messaging.py",
              "line": 77,
              "function": "use_db"
            },
            {
              "file": "campus/messaging.py",
              "line": 87,
              "function": "_import_into_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/messaging.py",
              "line": 59,
              "function": "seed_classes"
            },
            {
              "file": "campus/messaging.py",
              "line": 42,
              "function": "_join_class_too_many"
            }
          ],
          "storage": [
            "data/campus_store.json → classes"
          ]
        },
        {
          "url": "/api/campus/classes/leave",
          "methods": [
            "POST"
          ],
          "file": "campus/messaging.py",
          "line": 376,
          "function": "leave_class",
          "tables": [
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 175,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 119,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 120,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 79,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 95,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_notices",
              "file": "campus/messaging.py",
              "line": 103,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1040
                },
                {
                  "file": "init_db.py",
                  "line": 905
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/messaging.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 99,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 111,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/messaging.py",
              "line": 376,
              "function": "leave_class"
            },
            {
              "file": "campus/messaging.py",
              "line": 173,
              "function": "remove_member"
            },
            {
              "file": "campus/messaging.py",
              "line": 126,
              "function": "find_class"
            },
            {
              "file": "campus/messaging.py",
              "line": 116,
              "function": "all_classes"
            },
            {
              "file": "campus/messaging.py",
              "line": 67,
              "function": "_fmt_time"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/messaging.py",
              "line": 77,
              "function": "use_db"
            },
            {
              "file": "campus/messaging.py",
              "line": 87,
              "function": "_import_into_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/messaging.py",
              "line": 59,
              "function": "seed_classes"
            }
          ],
          "storage": [
            "data/campus_store.json → classes"
          ]
        },
        {
          "url": "/api/campus/broadcast/targets",
          "methods": [
            "GET"
          ],
          "file": "campus/messaging.py",
          "line": 543,
          "function": "broadcast_targets",
          "tables": [
            {
              "name": "class_schedule",
              "file": "campus/messaging.py",
              "line": 472,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 119,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 120,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 79,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 95,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_notices",
              "file": "campus/messaging.py",
              "line": 103,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1040
                },
                {
                  "file": "init_db.py",
                  "line": 905
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/messaging.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 99,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 111,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            },
            {
              "name": "departments",
              "file": "campus/messaging.py",
              "line": 514,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/messaging.py",
              "line": 543,
              "function": "broadcast_targets"
            },
            {
              "file": "campus/messaging.py",
              "line": 494,
              "function": "visible_courses"
            },
            {
              "file": "campus/messaging.py",
              "line": 476,
              "function": "course_table"
            },
            {
              "file": "campus/messaging.py",
              "line": 471,
              "function": "load_schedule"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/messaging.py",
              "line": 466,
              "function": "_plain_name"
            },
            {
              "file": "campus/messaging.py",
              "line": 504,
              "function": "course_recipients"
            },
            {
              "file": "campus/messaging.py",
              "line": 130,
              "function": "roster_ids"
            },
            {
              "file": "campus/messaging.py",
              "line": 135,
              "function": "member_ids"
            },
            {
              "file": "campus/messaging.py",
              "line": 126,
              "function": "find_class"
            },
            {
              "file": "campus/messaging.py",
              "line": 116,
              "function": "all_classes"
            },
            {
              "file": "campus/messaging.py",
              "line": 67,
              "function": "_fmt_time"
            },
            {
              "file": "campus/messaging.py",
              "line": 77,
              "function": "use_db"
            },
            {
              "file": "campus/messaging.py",
              "line": 87,
              "function": "_import_into_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/messaging.py",
              "line": 59,
              "function": "seed_classes"
            },
            {
              "file": "campus/messaging.py",
              "line": 513,
              "function": "department_names"
            }
          ],
          "storage": [
            "data/campus_store.json → classes"
          ]
        },
        {
          "url": "/api/campus/broadcast",
          "methods": [
            "POST"
          ],
          "file": "campus/messaging.py",
          "line": 565,
          "function": "send_broadcast",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "class_notices",
              "file": "campus/messaging.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1040
                },
                {
                  "file": "init_db.py",
                  "line": 905
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 197,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 79,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 95,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_notices",
              "file": "campus/messaging.py",
              "line": 103,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1040
                },
                {
                  "file": "init_db.py",
                  "line": 905
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/messaging.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 99,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 111,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            },
            {
              "name": "departments",
              "file": "campus/messaging.py",
              "line": 514,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "campus/messaging.py",
              "line": 472,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 119,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 120,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/messaging.py",
              "line": 565,
              "function": "send_broadcast"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/messaging.py",
              "line": 184,
              "function": "add_notice"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/messaging.py",
              "line": 77,
              "function": "use_db"
            },
            {
              "file": "campus/messaging.py",
              "line": 87,
              "function": "_import_into_db"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "campus/messaging.py",
              "line": 59,
              "function": "seed_classes"
            },
            {
              "file": "campus/messaging.py",
              "line": 519,
              "function": "resolve_target"
            },
            {
              "file": "campus/messaging.py",
              "line": 513,
              "function": "department_names"
            },
            {
              "file": "campus/messaging.py",
              "line": 494,
              "function": "visible_courses"
            },
            {
              "file": "campus/messaging.py",
              "line": 476,
              "function": "course_table"
            },
            {
              "file": "campus/messaging.py",
              "line": 471,
              "function": "load_schedule"
            },
            {
              "file": "campus/messaging.py",
              "line": 466,
              "function": "_plain_name"
            },
            {
              "file": "campus/messaging.py",
              "line": 504,
              "function": "course_recipients"
            },
            {
              "file": "campus/messaging.py",
              "line": 130,
              "function": "roster_ids"
            },
            {
              "file": "campus/messaging.py",
              "line": 135,
              "function": "member_ids"
            },
            {
              "file": "campus/messaging.py",
              "line": 126,
              "function": "find_class"
            },
            {
              "file": "campus/messaging.py",
              "line": 116,
              "function": "all_classes"
            },
            {
              "file": "campus/messaging.py",
              "line": 67,
              "function": "_fmt_time"
            }
          ],
          "storage": [
            "data/campus_store.json → classes",
            "data/campus_store.json → notices"
          ]
        },
        {
          "url": "/api/campus/advisor-messages",
          "methods": [
            "GET",
            "POST"
          ],
          "file": "campus/messaging.py",
          "line": 645,
          "function": "advisor_messages_route",
          "tables": [
            {
              "name": "advisor_messages",
              "file": "campus/messaging.py",
              "line": 599,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 136
                },
                {
                  "file": "init_db.py",
                  "line": 936
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 79,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 95,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_notices",
              "file": "campus/messaging.py",
              "line": 103,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1040
                },
                {
                  "file": "init_db.py",
                  "line": 905
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/messaging.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 99,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 111,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            },
            {
              "name": "advisor_messages",
              "file": "campus/messaging.py",
              "line": 611,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 136
                },
                {
                  "file": "init_db.py",
                  "line": 936
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/messaging.py",
              "line": 645,
              "function": "advisor_messages_route"
            },
            {
              "file": "campus/messaging.py",
              "line": 597,
              "function": "advisor_messages"
            },
            {
              "file": "campus/messaging.py",
              "line": 67,
              "function": "_fmt_time"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/messaging.py",
              "line": 77,
              "function": "use_db"
            },
            {
              "file": "campus/messaging.py",
              "line": 87,
              "function": "_import_into_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/messaging.py",
              "line": 59,
              "function": "seed_classes"
            },
            {
              "file": "campus/messaging.py",
              "line": 605,
              "function": "add_advisor_message"
            }
          ],
          "storage": [
            "data/campus_store.json → advisor_messages"
          ]
        },
        {
          "url": "/api/campus/advisor-messages/<int:msg_id>/reply",
          "methods": [
            "POST"
          ],
          "file": "campus/messaging.py",
          "line": 680,
          "function": "reply_advisor_message",
          "tables": [
            {
              "name": "advisor_messages",
              "file": "campus/messaging.py",
              "line": 599,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 136
                },
                {
                  "file": "init_db.py",
                  "line": 936
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 79,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_groups",
              "file": "campus/messaging.py",
              "line": 95,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 987
                },
                {
                  "file": "init_db.py",
                  "line": 884
                }
              ]
            },
            {
              "name": "class_notices",
              "file": "campus/messaging.py",
              "line": 103,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1040
                },
                {
                  "file": "init_db.py",
                  "line": 905
                }
              ]
            },
            {
              "name": "students",
              "file": "campus/messaging.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "class_group_members",
              "file": "campus/messaging.py",
              "line": 99,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1015
                },
                {
                  "file": "init_db.py",
                  "line": 894
                }
              ]
            },
            {
              "name": "class_notice_recipients",
              "file": "campus/messaging.py",
              "line": 111,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1100
                },
                {
                  "file": "init_db.py",
                  "line": 925
                }
              ]
            },
            {
              "name": "advisor_messages",
              "file": "campus/messaging.py",
              "line": 629,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 136
                },
                {
                  "file": "init_db.py",
                  "line": 936
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/messaging.py",
              "line": 680,
              "function": "reply_advisor_message"
            },
            {
              "file": "campus/messaging.py",
              "line": 597,
              "function": "advisor_messages"
            },
            {
              "file": "campus/messaging.py",
              "line": 67,
              "function": "_fmt_time"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/messaging.py",
              "line": 77,
              "function": "use_db"
            },
            {
              "file": "campus/messaging.py",
              "line": 87,
              "function": "_import_into_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/messaging.py",
              "line": 59,
              "function": "seed_classes"
            },
            {
              "file": "campus/messaging.py",
              "line": 624,
              "function": "reply_to_advisor_message"
            }
          ],
          "storage": [
            "data/campus_store.json → advisor_messages"
          ]
        }
      ],
      "frontend": [
        {
          "file": "static/announcements.html",
          "line": 53
        },
        {
          "file": "static/js/campus-life.js",
          "line": 882
        },
        {
          "file": "static/js/campus-life.js",
          "line": 912
        },
        {
          "file": "static/js/campus-life.js",
          "line": 1033
        },
        {
          "file": "static/js/campus-life.js",
          "line": 1049
        },
        {
          "file": "static/js/campus-life.js",
          "line": 1055
        },
        {
          "file": "static/js/campus-life.js",
          "line": 1105
        },
        {
          "file": "static/js/campus-life.js",
          "line": 1670
        },
        {
          "file": "static/js/campus-life.js",
          "line": 1691
        },
        {
          "file": "static/js/campus-life.js",
          "line": 1697
        },
        {
          "file": "static/js/campus-life.js",
          "line": 1702
        },
        {
          "file": "static/js/campus-shell.js",
          "line": 413
        },
        {
          "file": "static/js/home-portal.js",
          "line": 72
        },
        {
          "file": "static/js/meetings.js",
          "line": 24
        },
        {
          "file": "static/js/meetings.js",
          "line": 107
        },
        {
          "file": "static/js/meetings.js",
          "line": 163
        },
        {
          "file": "static/js/meetings.js",
          "line": 186
        },
        {
          "file": "static/js/meetings.js",
          "line": 196
        },
        {
          "file": "static/js/meetings.js",
          "line": 225
        },
        {
          "file": "static/js/meetings.js",
          "line": 233
        },
        {
          "file": "static/js/meetings.js",
          "line": 304
        },
        {
          "file": "static/js/meetings.js",
          "line": 333
        },
        {
          "file": "static/js/meetings.js",
          "line": 354
        },
        {
          "file": "static/js/meetings.js",
          "line": 366
        },
        {
          "file": "static/js/meetings.js",
          "line": 375
        },
        {
          "file": "static/js/meetings.js",
          "line": 380
        },
        {
          "file": "static/js/meetings.js",
          "line": 397
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 67
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 613
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 659
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 674
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 721
        }
      ]
    },
    {
      "id": "transport",
      "name": "交通資訊與校園偏好",
      "group": "校園生活",
      "summary": "提供交通資訊，讀取或儲存校園生活偏好。",
      "routes": [
        {
          "url": "/api/campus/transport",
          "methods": [
            "GET"
          ],
          "file": "campus/info.py",
          "line": 167,
          "function": "transport",
          "tables": [],
          "files": [
            {
              "file": "campus/info.py",
              "line": 167,
              "function": "transport"
            },
            {
              "file": "campus/info.py",
              "line": 40,
              "function": "_cached"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/prefs",
          "methods": [
            "GET",
            "PUT"
          ],
          "file": "campus/services.py",
          "line": 79,
          "function": "prefs",
          "tables": [
            {
              "name": "user_preferences",
              "file": "campus/services.py",
              "line": 97,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3878
                },
                {
                  "file": "init_db.py",
                  "line": 683
                }
              ]
            },
            {
              "name": "user_preferences",
              "file": "campus/services.py",
              "line": 94,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3878
                },
                {
                  "file": "init_db.py",
                  "line": 683
                }
              ]
            },
            {
              "name": "user_preferences",
              "file": "campus/services.py",
              "line": 55,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3878
                },
                {
                  "file": "init_db.py",
                  "line": 683
                }
              ]
            },
            {
              "name": "user_preferences",
              "file": "campus/services.py",
              "line": 23,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3878
                },
                {
                  "file": "init_db.py",
                  "line": 683
                }
              ]
            },
            {
              "name": "user_preferences",
              "file": "campus/services.py",
              "line": 35,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3878
                },
                {
                  "file": "init_db.py",
                  "line": 683
                }
              ]
            },
            {
              "name": "users",
              "file": "campus/services.py",
              "line": 33,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "user_preferences",
              "file": "campus/services.py",
              "line": 66,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3878
                },
                {
                  "file": "init_db.py",
                  "line": 683
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/services.py",
              "line": 79,
              "function": "prefs"
            },
            {
              "file": "campus/services.py",
              "line": 51,
              "function": "get_pinned"
            },
            {
              "file": "campus/services.py",
              "line": 43,
              "function": "_json_prefs_key"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/services.py",
              "line": 21,
              "function": "_prefs_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/services.py",
              "line": 63,
              "function": "set_pinned"
            }
          ],
          "storage": [
            "data/campus_store.json → prefs"
          ]
        }
      ],
      "frontend": [
        {
          "file": "static/js/campus-life.js",
          "line": 842
        },
        {
          "file": "static/js/campus-shell.js",
          "line": 325
        },
        {
          "file": "static/js/campus-shell.js",
          "line": 364
        },
        {
          "file": "static/js/tour.js",
          "line": 2
        },
        {
          "file": "static/js/tour.js",
          "line": 172
        },
        {
          "file": "static/js/tour.js",
          "line": 188
        }
      ]
    },
    {
      "id": "admin-cases",
      "name": "行政案件工作台、補件與處室分工",
      "group": "校務",
      "summary": "學生送出申請後依類別分流；承辦處室可分派、要求補件、重新受理與結案，案件及附件依身分隔離。",
      "routes": [
        {
          "url": "/api/campus/admin-cases/config",
          "methods": [
            "GET",
            "PUT"
          ],
          "file": "campus/admin_cases.py",
          "line": 290,
          "function": "config",
          "tables": [
            {
              "name": "admin_cases",
              "file": "campus/admin_cases.py",
              "line": 97,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 59
                }
              ]
            },
            {
              "name": "admin_cases",
              "file": "campus/admin_cases.py",
              "line": 74,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 59
                }
              ]
            },
            {
              "name": "users",
              "file": "campus/admin_cases.py",
              "line": 33,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/admin_cases.py",
              "line": 290,
              "function": "config"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 62,
              "function": "assignments"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 94,
              "function": "cases"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 77,
              "function": "_decode_case"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 73,
              "function": "use_db"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 154,
              "function": "offices"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 253,
              "function": "validate_workflow"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 32,
              "function": "accounts"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 158,
              "function": "workflows"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            }
          ],
          "storage": [
            "data/campus_store.json → admin_cases",
            "data/campus_store.json → admin_office_catalog",
            "data/campus_store.json → admin_offices",
            "data/campus_store.json → admin_workflows"
          ]
        },
        {
          "url": "/api/campus/admin-cases",
          "methods": [
            "GET",
            "POST"
          ],
          "file": "campus/admin_cases.py",
          "line": 347,
          "function": "collection",
          "tables": [
            {
              "name": "admin_cases",
              "file": "campus/admin_cases.py",
              "line": 97,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 59
                }
              ]
            },
            {
              "name": "admin_cases",
              "file": "campus/admin_cases.py",
              "line": 74,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 59
                }
              ]
            },
            {
              "name": "admin_cases",
              "file": "campus/admin_cases.py",
              "line": 117,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 59
                }
              ]
            },
            {
              "name": "admin_cases",
              "file": "campus/admin_cases.py",
              "line": 125,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 59
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/admin_cases.py",
              "line": 347,
              "function": "collection"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 24,
              "function": "today"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 158,
              "function": "workflows"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 185,
              "function": "visible"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 169,
              "function": "can_manage"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 62,
              "function": "assignments"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 163,
              "function": "owns"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 94,
              "function": "cases"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 77,
              "function": "_decode_case"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 73,
              "function": "use_db"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 190,
              "function": "payload"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 28,
              "function": "stamp"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 246,
              "function": "text"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 113,
              "function": "insert_case"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 201,
              "function": "history"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 232,
              "function": "save_files"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 210,
              "function": "upload_root"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 214,
              "function": "read_uploads"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 239,
              "function": "form_data"
            }
          ],
          "storage": [
            "data/campus_store.json → admin_cases",
            "data/campus_store.json → admin_offices",
            "data/campus_store.json → admin_workflows"
          ]
        },
        {
          "url": "/api/campus/admin-cases/<int:case_id>",
          "methods": [
            "GET",
            "POST"
          ],
          "file": "campus/admin_cases.py",
          "line": 397,
          "function": "case_detail",
          "tables": [
            {
              "name": "users",
              "file": "campus/admin_cases.py",
              "line": 33,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "admin_cases",
              "file": "campus/admin_cases.py",
              "line": 139,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 59
                }
              ]
            },
            {
              "name": "admin_cases",
              "file": "campus/admin_cases.py",
              "line": 74,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 59
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "admin_cases",
              "file": "campus/admin_cases.py",
              "line": 106,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 59
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/admin_cases.py",
              "line": 397,
              "function": "case_detail"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 24,
              "function": "today"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 62,
              "function": "assignments"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 32,
              "function": "accounts"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 154,
              "function": "offices"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 246,
              "function": "text"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 28,
              "function": "stamp"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 190,
              "function": "payload"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 163,
              "function": "owns"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 169,
              "function": "can_manage"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 136,
              "function": "save_case"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 73,
              "function": "use_db"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 232,
              "function": "save_files"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 210,
              "function": "upload_root"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 214,
              "function": "read_uploads"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 185,
              "function": "visible"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 201,
              "function": "history"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 239,
              "function": "form_data"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 103,
              "function": "get_case"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 77,
              "function": "_decode_case"
            }
          ],
          "storage": [
            "data/campus_store.json → admin_cases",
            "data/campus_store.json → admin_office_catalog",
            "data/campus_store.json → admin_offices"
          ]
        },
        {
          "url": "/api/campus/admin-cases/<int:case_id>/files/<file_id>",
          "methods": [
            "GET"
          ],
          "file": "campus/admin_cases.py",
          "line": 497,
          "function": "download",
          "tables": [
            {
              "name": "admin_cases",
              "file": "campus/admin_cases.py",
              "line": 106,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 59
                }
              ]
            },
            {
              "name": "admin_cases",
              "file": "campus/admin_cases.py",
              "line": 74,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 59
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/admin_cases.py",
              "line": 497,
              "function": "download"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 185,
              "function": "visible"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 169,
              "function": "can_manage"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 62,
              "function": "assignments"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 163,
              "function": "owns"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 210,
              "function": "upload_root"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 103,
              "function": "get_case"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 77,
              "function": "_decode_case"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/admin_cases.py",
              "line": 73,
              "function": "use_db"
            }
          ],
          "storage": [
            "data/campus_store.json → admin_cases",
            "data/campus_store.json → admin_offices"
          ]
        }
      ],
      "frontend": [
        {
          "file": "static/js/admin-workbench.js",
          "line": 38
        },
        {
          "file": "static/js/admin-workbench.js",
          "line": 52
        },
        {
          "file": "static/js/admin-workbench.js",
          "line": 56
        },
        {
          "file": "static/js/admin-workbench.js",
          "line": 107
        },
        {
          "file": "static/js/admin-workbench.js",
          "line": 115
        },
        {
          "file": "static/js/admin-workbench.js",
          "line": 208
        },
        {
          "file": "static/js/admin-workbench.js",
          "line": 244
        },
        {
          "file": "static/js/admin-workbench.js",
          "line": 253
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 70
        }
      ]
    },
    {
      "id": "public-site",
      "name": "公開網址、QR Code 與 LINE 分享",
      "group": "系統",
      "summary": "使用固定公開首頁網址產生 QR Code 與 LINE 分享入口，不包含個人資料。",
      "routes": [
        {
          "url": "/api/public-site",
          "methods": [
            "GET"
          ],
          "file": "public_portal.py",
          "line": 41,
          "function": "public_site",
          "tables": [],
          "files": [
            {
              "file": "public_portal.py",
              "line": 41,
              "function": "public_site"
            },
            {
              "file": "public_portal.py",
              "line": 14,
              "function": "public_site_url"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/public-site/qr.svg",
          "methods": [
            "GET"
          ],
          "file": "public_portal.py",
          "line": 52,
          "function": "public_site_qr",
          "tables": [],
          "files": [
            {
              "file": "public_portal.py",
              "line": 52,
              "function": "public_site_qr"
            },
            {
              "file": "public_portal.py",
              "line": 14,
              "function": "public_site_url"
            }
          ],
          "storage": []
        }
      ],
      "frontend": [
        {
          "file": "static/js/campus-access.js",
          "line": 38
        },
        {
          "file": "static/js/campus-access.js",
          "line": 57
        }
      ]
    },
    {
      "id": "admin",
      "name": "管理、稽核與系統狀態",
      "group": "系統",
      "summary": "依端點檢查權限，處理管理查詢、系統檢查或外部平台連結。",
      "routes": [
        {
          "url": "/api/admin/db-status",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 269,
          "function": "get_db_status",
          "tables": [],
          "files": [
            {
              "file": "admin_core.py",
              "line": 269,
              "function": "get_db_status"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/users",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 306,
          "function": "list_users",
          "tables": [
            {
              "name": "users",
              "file": "admin_core.py",
              "line": 311,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "students",
              "file": "admin_core.py",
              "line": 311,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 306,
              "function": "list_users"
            },
            {
              "file": "admin_core.py",
              "line": 49,
              "function": "_display_role"
            },
            {
              "file": "admin_core.py",
              "line": 112,
              "function": "_sanitize_permissions"
            },
            {
              "file": "admin_core.py",
              "line": 83,
              "function": "_default_permissions_for_role"
            },
            {
              "file": "admin_core.py",
              "line": 96,
              "function": "_matches_password"
            },
            {
              "file": "admin_core.py",
              "line": 91,
              "function": "_system_default_password"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/users",
          "methods": [
            "POST"
          ],
          "file": "admin_core.py",
          "line": 358,
          "function": "create_user",
          "tables": [
            {
              "name": "users",
              "file": "admin_core.py",
              "line": 406,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "users",
              "file": "admin_core.py",
              "line": 419,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "students",
              "file": "admin_core.py",
              "line": 411,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "students",
              "file": "admin_core.py",
              "line": 413,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 358,
              "function": "create_user"
            },
            {
              "file": "admin_core.py",
              "line": 61,
              "function": "_sync_admin_workbench_office"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            },
            {
              "file": "admin_core.py",
              "line": 112,
              "function": "_sanitize_permissions"
            },
            {
              "file": "admin_core.py",
              "line": 83,
              "function": "_default_permissions_for_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/users/<int:user_id>",
          "methods": [
            "PUT"
          ],
          "file": "admin_core.py",
          "line": 454,
          "function": "update_user",
          "tables": [
            {
              "name": "users",
              "file": "admin_core.py",
              "line": 457,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "users",
              "file": "admin_core.py",
              "line": 505,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "students",
              "file": "admin_core.py",
              "line": 524,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "users",
              "file": "admin_core.py",
              "line": 537,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "users",
              "file": "admin_core.py",
              "line": 544,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "students",
              "file": "admin_core.py",
              "line": 526,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 454,
              "function": "update_user"
            },
            {
              "file": "admin_core.py",
              "line": 61,
              "function": "_sync_admin_workbench_office"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            },
            {
              "file": "admin_core.py",
              "line": 112,
              "function": "_sanitize_permissions"
            },
            {
              "file": "admin_core.py",
              "line": 83,
              "function": "_default_permissions_for_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/users/<int:user_id>",
          "methods": [
            "DELETE"
          ],
          "file": "admin_core.py",
          "line": 581,
          "function": "delete_user",
          "tables": [
            {
              "name": "users",
              "file": "admin_core.py",
              "line": 582,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "users",
              "file": "admin_core.py",
              "line": 599,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "users",
              "file": "admin_core.py",
              "line": 593,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 581,
              "function": "delete_user"
            },
            {
              "file": "admin_core.py",
              "line": 61,
              "function": "_sync_admin_workbench_office"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/credentials/query",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 618,
          "function": "query_user_credentials",
          "tables": [
            {
              "name": "users",
              "file": "admin_core.py",
              "line": 624,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "students",
              "file": "admin_core.py",
              "line": 624,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 618,
              "function": "query_user_credentials"
            },
            {
              "file": "admin_core.py",
              "line": 96,
              "function": "_matches_password"
            },
            {
              "file": "admin_core.py",
              "line": 49,
              "function": "_display_role"
            },
            {
              "file": "admin_core.py",
              "line": 91,
              "function": "_system_default_password"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/users/<int:user_id>/reset-password",
          "methods": [
            "POST"
          ],
          "file": "admin_core.py",
          "line": 712,
          "function": "reset_user_password",
          "tables": [
            {
              "name": "users",
              "file": "admin_core.py",
              "line": 718,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "users",
              "file": "admin_core.py",
              "line": 732,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 712,
              "function": "reset_user_password"
            },
            {
              "file": "admin_core.py",
              "line": 91,
              "function": "_system_default_password"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/users/<int:user_id>/credential-info",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 768,
          "function": "get_user_credential_info",
          "tables": [
            {
              "name": "users",
              "file": "admin_core.py",
              "line": 770,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "students",
              "file": "admin_core.py",
              "line": 770,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 768,
              "function": "get_user_credential_info"
            },
            {
              "file": "admin_core.py",
              "line": 96,
              "function": "_matches_password"
            },
            {
              "file": "admin_core.py",
              "line": 49,
              "function": "_display_role"
            },
            {
              "file": "admin_core.py",
              "line": 91,
              "function": "_system_default_password"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/departments",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 839,
          "function": "list_departments",
          "tables": [
            {
              "name": "students",
              "file": "admin_core.py",
              "line": 840,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "course_map",
              "file": "admin_core.py",
              "line": 840,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1358
                },
                {
                  "file": "init_db.py",
                  "line": 84
                }
              ]
            },
            {
              "name": "departments",
              "file": "admin_core.py",
              "line": 840,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 839,
              "function": "list_departments"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/departments",
          "methods": [
            "POST"
          ],
          "file": "admin_core.py",
          "line": 851,
          "function": "create_department",
          "tables": [
            {
              "name": "departments",
              "file": "admin_core.py",
              "line": 865,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            },
            {
              "name": "departments",
              "file": "admin_core.py",
              "line": 869,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            },
            {
              "name": "departments",
              "file": "admin_core.py",
              "line": 873,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 851,
              "function": "create_department"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/departments/<string:dept_id>",
          "methods": [
            "PUT"
          ],
          "file": "admin_core.py",
          "line": 892,
          "function": "update_department",
          "tables": [
            {
              "name": "departments",
              "file": "admin_core.py",
              "line": 895,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            },
            {
              "name": "departments",
              "file": "admin_core.py",
              "line": 906,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            },
            {
              "name": "departments",
              "file": "admin_core.py",
              "line": 910,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 892,
              "function": "update_department"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/departments/<string:dept_id>",
          "methods": [
            "DELETE"
          ],
          "file": "admin_core.py",
          "line": 930,
          "function": "delete_department",
          "tables": [
            {
              "name": "departments",
              "file": "admin_core.py",
              "line": 932,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            },
            {
              "name": "students",
              "file": "admin_core.py",
              "line": 937,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "course_map",
              "file": "admin_core.py",
              "line": 938,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1358
                },
                {
                  "file": "init_db.py",
                  "line": 84
                }
              ]
            },
            {
              "name": "graduation_requirements",
              "file": "admin_core.py",
              "line": 939,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1738
                },
                {
                  "file": "init_db.py",
                  "line": 317
                }
              ]
            },
            {
              "name": "departments",
              "file": "admin_core.py",
              "line": 949,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 930,
              "function": "delete_department"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/course-map",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 982,
          "function": "list_course_map",
          "tables": [
            {
              "name": "course_map",
              "file": "admin_core.py",
              "line": 987,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1358
                },
                {
                  "file": "init_db.py",
                  "line": 84
                }
              ]
            },
            {
              "name": "departments",
              "file": "admin_core.py",
              "line": 987,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 982,
              "function": "list_course_map"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/course-map",
          "methods": [
            "POST"
          ],
          "file": "admin_core.py",
          "line": 1016,
          "function": "create_course",
          "tables": [
            {
              "name": "course_map",
              "file": "admin_core.py",
              "line": 1042,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1358
                },
                {
                  "file": "init_db.py",
                  "line": 84
                }
              ]
            },
            {
              "name": "departments",
              "file": "admin_core.py",
              "line": 1055,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            },
            {
              "name": "course_map",
              "file": "admin_core.py",
              "line": 1060,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1358
                },
                {
                  "file": "init_db.py",
                  "line": 84
                }
              ]
            },
            {
              "name": "course_map",
              "file": "admin_core.py",
              "line": 1050,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1358
                },
                {
                  "file": "init_db.py",
                  "line": 84
                }
              ]
            },
            {
              "name": "departments",
              "file": "admin_core.py",
              "line": 1057,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            },
            {
              "name": "course_map",
              "file": "admin_core.py",
              "line": 976,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1358
                },
                {
                  "file": "init_db.py",
                  "line": 84
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1016,
              "function": "create_course"
            },
            {
              "file": "admin_core.py",
              "line": 964,
              "function": "_has_circular_prerequisite"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/course-map/<string:course_id>",
          "methods": [
            "PUT"
          ],
          "file": "admin_core.py",
          "line": 1084,
          "function": "update_course",
          "tables": [
            {
              "name": "course_map",
              "file": "admin_core.py",
              "line": 1087,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1358
                },
                {
                  "file": "init_db.py",
                  "line": 84
                }
              ]
            },
            {
              "name": "course_map",
              "file": "admin_core.py",
              "line": 1119,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1358
                },
                {
                  "file": "init_db.py",
                  "line": 84
                }
              ]
            },
            {
              "name": "course_map",
              "file": "admin_core.py",
              "line": 1109,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1358
                },
                {
                  "file": "init_db.py",
                  "line": 84
                }
              ]
            },
            {
              "name": "course_map",
              "file": "admin_core.py",
              "line": 976,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1358
                },
                {
                  "file": "init_db.py",
                  "line": 84
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1084,
              "function": "update_course"
            },
            {
              "file": "admin_core.py",
              "line": 964,
              "function": "_has_circular_prerequisite"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/course-map/<string:course_id>",
          "methods": [
            "DELETE"
          ],
          "file": "admin_core.py",
          "line": 1147,
          "function": "delete_course",
          "tables": [
            {
              "name": "course_map",
              "file": "admin_core.py",
              "line": 1149,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1358
                },
                {
                  "file": "init_db.py",
                  "line": 84
                }
              ]
            },
            {
              "name": "course_map",
              "file": "admin_core.py",
              "line": 1154,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1358
                },
                {
                  "file": "init_db.py",
                  "line": 84
                }
              ]
            },
            {
              "name": "student_credits",
              "file": "admin_core.py",
              "line": 1163,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2454
                },
                {
                  "file": "init_db.py",
                  "line": 104
                }
              ]
            },
            {
              "name": "course_map",
              "file": "admin_core.py",
              "line": 1170,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1358
                },
                {
                  "file": "init_db.py",
                  "line": 84
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1147,
              "function": "delete_course"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/graduation-requirements",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 1220,
          "function": "list_graduation_requirements",
          "tables": [
            {
              "name": "graduation_requirements",
              "file": "admin_core.py",
              "line": 1221,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1738
                },
                {
                  "file": "init_db.py",
                  "line": 317
                }
              ]
            },
            {
              "name": "departments",
              "file": "admin_core.py",
              "line": 1221,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1530
                },
                {
                  "file": "init_db.py",
                  "line": 41
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1220,
              "function": "list_graduation_requirements"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/graduation-requirements",
          "methods": [
            "POST"
          ],
          "file": "admin_core.py",
          "line": 1231,
          "function": "create_graduation_requirement",
          "tables": [
            {
              "name": "graduation_requirements",
              "file": "admin_core.py",
              "line": 1249,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1738
                },
                {
                  "file": "init_db.py",
                  "line": 317
                }
              ]
            },
            {
              "name": "graduation_requirements",
              "file": "admin_core.py",
              "line": 1268,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1738
                },
                {
                  "file": "init_db.py",
                  "line": 317
                }
              ]
            },
            {
              "name": "graduation_requirements",
              "file": "admin_core.py",
              "line": 1252,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1738
                },
                {
                  "file": "init_db.py",
                  "line": 317
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1231,
              "function": "create_graduation_requirement"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            },
            {
              "file": "admin_core.py",
              "line": 1185,
              "function": "_validate_grad_req_values"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/graduation-requirements/<int:req_id>",
          "methods": [
            "PUT"
          ],
          "file": "admin_core.py",
          "line": 1289,
          "function": "update_graduation_requirement",
          "tables": [
            {
              "name": "graduation_requirements",
              "file": "admin_core.py",
              "line": 1291,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1738
                },
                {
                  "file": "init_db.py",
                  "line": 317
                }
              ]
            },
            {
              "name": "graduation_requirements",
              "file": "admin_core.py",
              "line": 1300,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1738
                },
                {
                  "file": "init_db.py",
                  "line": 317
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1289,
              "function": "update_graduation_requirement"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            },
            {
              "file": "admin_core.py",
              "line": 1185,
              "function": "_validate_grad_req_values"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/graduation-requirements/<int:req_id>",
          "methods": [
            "DELETE"
          ],
          "file": "admin_core.py",
          "line": 1322,
          "function": "delete_graduation_requirement",
          "tables": [
            {
              "name": "graduation_requirements",
              "file": "admin_core.py",
              "line": 1323,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1738
                },
                {
                  "file": "init_db.py",
                  "line": 317
                }
              ]
            },
            {
              "name": "graduation_requirements",
              "file": "admin_core.py",
              "line": 1327,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1738
                },
                {
                  "file": "init_db.py",
                  "line": 317
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1322,
              "function": "delete_graduation_requirement"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/knowledge-categories",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 1344,
          "function": "list_knowledge_categories",
          "tables": [
            {
              "name": "knowledge_base",
              "file": "admin_core.py",
              "line": 1345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1765
                },
                {
                  "file": "init_db.py",
                  "line": 181
                }
              ]
            },
            {
              "name": "synonym_dictionary",
              "file": "admin_core.py",
              "line": 1345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            },
            {
              "name": "knowledge_categories",
              "file": "admin_core.py",
              "line": 1345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1795
                },
                {
                  "file": "init_db.py",
                  "line": 152
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1344,
              "function": "list_knowledge_categories"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/knowledge-categories",
          "methods": [
            "POST"
          ],
          "file": "admin_core.py",
          "line": 1356,
          "function": "create_knowledge_category",
          "tables": [
            {
              "name": "knowledge_categories",
              "file": "admin_core.py",
              "line": 1370,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1795
                },
                {
                  "file": "init_db.py",
                  "line": 152
                }
              ]
            },
            {
              "name": "knowledge_categories",
              "file": "admin_core.py",
              "line": 1374,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1795
                },
                {
                  "file": "init_db.py",
                  "line": 152
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1356,
              "function": "create_knowledge_category"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/knowledge-categories/<int:category_id>",
          "methods": [
            "PUT"
          ],
          "file": "admin_core.py",
          "line": 1394,
          "function": "update_knowledge_category",
          "tables": [
            {
              "name": "knowledge_categories",
              "file": "admin_core.py",
              "line": 1396,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1795
                },
                {
                  "file": "init_db.py",
                  "line": 152
                }
              ]
            },
            {
              "name": "knowledge_categories",
              "file": "admin_core.py",
              "line": 1412,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1795
                },
                {
                  "file": "init_db.py",
                  "line": 152
                }
              ]
            },
            {
              "name": "knowledge_categories",
              "file": "admin_core.py",
              "line": 1416,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1795
                },
                {
                  "file": "init_db.py",
                  "line": 152
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1394,
              "function": "update_knowledge_category"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/knowledge-categories/<int:category_id>",
          "methods": [
            "DELETE"
          ],
          "file": "admin_core.py",
          "line": 1436,
          "function": "delete_knowledge_category",
          "tables": [
            {
              "name": "knowledge_categories",
              "file": "admin_core.py",
              "line": 1437,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1795
                },
                {
                  "file": "init_db.py",
                  "line": 152
                }
              ]
            },
            {
              "name": "knowledge_base",
              "file": "admin_core.py",
              "line": 1442,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1765
                },
                {
                  "file": "init_db.py",
                  "line": 181
                }
              ]
            },
            {
              "name": "synonym_dictionary",
              "file": "admin_core.py",
              "line": 1443,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            },
            {
              "name": "knowledge_categories",
              "file": "admin_core.py",
              "line": 1452,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1795
                },
                {
                  "file": "init_db.py",
                  "line": 152
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1436,
              "function": "delete_knowledge_category"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/synonyms",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 1469,
          "function": "list_synonyms",
          "tables": [
            {
              "name": "synonym_dictionary",
              "file": "admin_core.py",
              "line": 1473,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            },
            {
              "name": "knowledge_categories",
              "file": "admin_core.py",
              "line": 1473,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1795
                },
                {
                  "file": "init_db.py",
                  "line": 152
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1469,
              "function": "list_synonyms"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/synonyms",
          "methods": [
            "POST"
          ],
          "file": "admin_core.py",
          "line": 1495,
          "function": "create_synonym",
          "tables": [
            {
              "name": "synonym_dictionary",
              "file": "admin_core.py",
              "line": 1516,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            },
            {
              "name": "synonym_dictionary",
              "file": "admin_core.py",
              "line": 1520,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            },
            {
              "name": "knowledge_categories",
              "file": "admin_core.py",
              "line": 1503,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1795
                },
                {
                  "file": "init_db.py",
                  "line": 152
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1495,
              "function": "create_synonym"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/synonyms/<int:synonym_id>",
          "methods": [
            "PUT"
          ],
          "file": "admin_core.py",
          "line": 1543,
          "function": "update_synonym",
          "tables": [
            {
              "name": "synonym_dictionary",
              "file": "admin_core.py",
              "line": 1545,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            },
            {
              "name": "synonym_dictionary",
              "file": "admin_core.py",
              "line": 1561,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            },
            {
              "name": "synonym_dictionary",
              "file": "admin_core.py",
              "line": 1565,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1543,
              "function": "update_synonym"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/synonyms/<int:synonym_id>",
          "methods": [
            "DELETE"
          ],
          "file": "admin_core.py",
          "line": 1585,
          "function": "delete_synonym",
          "tables": [
            {
              "name": "synonym_dictionary",
              "file": "admin_core.py",
              "line": 1586,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            },
            {
              "name": "synonym_dictionary",
              "file": "admin_core.py",
              "line": 1590,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1585,
              "function": "delete_synonym"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/core/audit-logs",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 1612,
          "function": "list_audit_logs",
          "tables": [
            {
              "name": "audit_logs",
              "file": "admin_core.py",
              "line": 1621,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1612,
              "function": "list_audit_logs"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/audit-logs",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 1612,
          "function": "list_audit_logs",
          "tables": [
            {
              "name": "audit_logs",
              "file": "admin_core.py",
              "line": 1621,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1612,
              "function": "list_audit_logs"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/search-logs",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 1652,
          "function": "list_search_logs",
          "tables": [
            {
              "name": "search_logs",
              "file": "admin_core.py",
              "line": 1659,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2308
                },
                {
                  "file": "init_db.py",
                  "line": 442
                }
              ]
            },
            {
              "name": "search_logs",
              "file": "admin_core.py",
              "line": 1670,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2308
                },
                {
                  "file": "init_db.py",
                  "line": 442
                }
              ]
            },
            {
              "name": "search_logs",
              "file": "admin_core.py",
              "line": 1677,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2308
                },
                {
                  "file": "init_db.py",
                  "line": 442
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1652,
              "function": "list_search_logs"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/core/unmatched-queries",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 1704,
          "function": "list_unmatched_queries",
          "tables": [
            {
              "name": "unmatched_queries",
              "file": "admin_core.py",
              "line": 1706,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3721
                },
                {
                  "file": "init_db.py",
                  "line": 273
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1704,
              "function": "list_unmatched_queries"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/unmatched-queries",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 1704,
          "function": "list_unmatched_queries",
          "tables": [
            {
              "name": "unmatched_queries",
              "file": "admin_core.py",
              "line": 1706,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3721
                },
                {
                  "file": "init_db.py",
                  "line": 273
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1704,
              "function": "list_unmatched_queries"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/core/unmatched-queries/convert-synonym",
          "methods": [
            "POST"
          ],
          "file": "admin_core.py",
          "line": 1718,
          "function": "convert_unmatched_to_synonym",
          "tables": [
            {
              "name": "synonym_dictionary",
              "file": "admin_core.py",
              "line": 1736,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            },
            {
              "name": "synonym_dictionary",
              "file": "admin_core.py",
              "line": 1739,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            },
            {
              "name": "synonym_dictionary",
              "file": "admin_core.py",
              "line": 1743,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            },
            {
              "name": "unmatched_queries",
              "file": "admin_core.py",
              "line": 1751,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3721
                },
                {
                  "file": "init_db.py",
                  "line": 273
                }
              ]
            },
            {
              "name": "unmatched_queries",
              "file": "admin_core.py",
              "line": 1755,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3721
                },
                {
                  "file": "init_db.py",
                  "line": 273
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1718,
              "function": "convert_unmatched_to_synonym"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/unmatched-queries/convert-synonym",
          "methods": [
            "POST"
          ],
          "file": "admin_core.py",
          "line": 1718,
          "function": "convert_unmatched_to_synonym",
          "tables": [
            {
              "name": "synonym_dictionary",
              "file": "admin_core.py",
              "line": 1736,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            },
            {
              "name": "synonym_dictionary",
              "file": "admin_core.py",
              "line": 1739,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            },
            {
              "name": "synonym_dictionary",
              "file": "admin_core.py",
              "line": 1743,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            },
            {
              "name": "unmatched_queries",
              "file": "admin_core.py",
              "line": 1751,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3721
                },
                {
                  "file": "init_db.py",
                  "line": 273
                }
              ]
            },
            {
              "name": "unmatched_queries",
              "file": "admin_core.py",
              "line": 1755,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3721
                },
                {
                  "file": "init_db.py",
                  "line": 273
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1718,
              "function": "convert_unmatched_to_synonym"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/core/unmatched-queries/<int:query_id>/status",
          "methods": [
            "PUT"
          ],
          "file": "admin_core.py",
          "line": 1782,
          "function": "update_unmatched_status",
          "tables": [
            {
              "name": "unmatched_queries",
              "file": "admin_core.py",
              "line": 1790,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3721
                },
                {
                  "file": "init_db.py",
                  "line": 273
                }
              ]
            },
            {
              "name": "unmatched_queries",
              "file": "admin_core.py",
              "line": 1794,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3721
                },
                {
                  "file": "init_db.py",
                  "line": 273
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1782,
              "function": "update_unmatched_status"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/unmatched-queries/<int:query_id>/status",
          "methods": [
            "PUT"
          ],
          "file": "admin_core.py",
          "line": 1782,
          "function": "update_unmatched_status",
          "tables": [
            {
              "name": "unmatched_queries",
              "file": "admin_core.py",
              "line": 1790,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3721
                },
                {
                  "file": "init_db.py",
                  "line": 273
                }
              ]
            },
            {
              "name": "unmatched_queries",
              "file": "admin_core.py",
              "line": 1794,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3721
                },
                {
                  "file": "init_db.py",
                  "line": 273
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1782,
              "function": "update_unmatched_status"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/core/visitor-logs",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 1814,
          "function": "list_visitor_logs",
          "tables": [
            {
              "name": "visitor_logs",
              "file": "admin_core.py",
              "line": 1821,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3911
                },
                {
                  "file": "init_db.py",
                  "line": 335
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1814,
              "function": "list_visitor_logs"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/visitor-logs",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 1814,
          "function": "list_visitor_logs",
          "tables": [
            {
              "name": "visitor_logs",
              "file": "admin_core.py",
              "line": 1821,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3911
                },
                {
                  "file": "init_db.py",
                  "line": 335
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1814,
              "function": "list_visitor_logs"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/core/visitor-logs/export.csv",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 1835,
          "function": "export_visitor_logs",
          "tables": [
            {
              "name": "visitor_logs",
              "file": "admin_core.py",
              "line": 1836,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3911
                },
                {
                  "file": "init_db.py",
                  "line": 335
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1835,
              "function": "export_visitor_logs"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/visitor-logs/export.csv",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 1835,
          "function": "export_visitor_logs",
          "tables": [
            {
              "name": "visitor_logs",
              "file": "admin_core.py",
              "line": 1836,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3911
                },
                {
                  "file": "init_db.py",
                  "line": 335
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1835,
              "function": "export_visitor_logs"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/password-reset-requests",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 1888,
          "function": "list_password_reset_requests",
          "tables": [
            {
              "name": "password_reset_requests",
              "file": "admin_core.py",
              "line": 1890,
              "schema": [
                {
                  "file": "init_db.py",
                  "line": 360
                }
              ]
            },
            {
              "name": "users",
              "file": "admin_core.py",
              "line": 1890,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1888,
              "function": "list_password_reset_requests"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/password-reset-requests/<int:request_id>/resolve",
          "methods": [
            "POST"
          ],
          "file": "admin_core.py",
          "line": 1902,
          "function": "resolve_password_reset_request",
          "tables": [
            {
              "name": "password_reset_requests",
              "file": "admin_core.py",
              "line": 1903,
              "schema": [
                {
                  "file": "init_db.py",
                  "line": 360
                }
              ]
            },
            {
              "name": "password_reset_requests",
              "file": "admin_core.py",
              "line": 1908,
              "schema": [
                {
                  "file": "init_db.py",
                  "line": 360
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1902,
              "function": "resolve_password_reset_request"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/maintenance",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 1919,
          "function": "get_maintenance_mode",
          "tables": [],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1919,
              "function": "get_maintenance_mode"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/maintenance",
          "methods": [
            "POST"
          ],
          "file": "admin_core.py",
          "line": 1926,
          "function": "set_maintenance_mode",
          "tables": [],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1926,
              "function": "set_maintenance_mode"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/student-credits",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 1953,
          "function": "list_student_credits",
          "tables": [
            {
              "name": "student_credits",
              "file": "admin_core.py",
              "line": 1959,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2454
                },
                {
                  "file": "init_db.py",
                  "line": 104
                }
              ]
            },
            {
              "name": "students",
              "file": "admin_core.py",
              "line": 1959,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "course_map",
              "file": "admin_core.py",
              "line": 1959,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1358
                },
                {
                  "file": "init_db.py",
                  "line": 84
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1953,
              "function": "list_student_credits"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/attendance-records",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 2008,
          "function": "list_attendance_records",
          "tables": [
            {
              "name": "attendance_records",
              "file": "admin_core.py",
              "line": 2013,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            },
            {
              "name": "students",
              "file": "admin_core.py",
              "line": 2013,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 2008,
              "function": "list_attendance_records"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/student-records",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 2054,
          "function": "list_student_records",
          "tables": [
            {
              "name": "student_records",
              "file": "admin_core.py",
              "line": 2060,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3420
                },
                {
                  "file": "init_db.py",
                  "line": 1030
                }
              ]
            },
            {
              "name": "students",
              "file": "admin_core.py",
              "line": 2060,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 2054,
              "function": "list_student_records"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/meetings",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 2106,
          "function": "admin_list_meetings",
          "tables": [],
          "files": [
            {
              "file": "admin_core.py",
              "line": 2106,
              "function": "admin_list_meetings"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/meetings/<int:meeting_id>/cancel",
          "methods": [
            "POST"
          ],
          "file": "admin_core.py",
          "line": 2237,
          "function": "admin_cancel_meeting",
          "tables": [],
          "files": [
            {
              "file": "admin_core.py",
              "line": 2237,
              "function": "admin_cancel_meeting"
            },
            {
              "file": "admin_core.py",
              "line": 149,
              "function": "_get_current_actor"
            },
            {
              "file": "admin_core.py",
              "line": 135,
              "function": "_get_effective_role"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/records/overview",
          "methods": [
            "GET"
          ],
          "file": "admin_core.py",
          "line": 2263,
          "function": "admin_records_overview",
          "tables": [
            {
              "name": "audit_logs",
              "file": "admin_core.py",
              "line": 2272,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "visitor_logs",
              "file": "admin_core.py",
              "line": 2273,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3911
                },
                {
                  "file": "init_db.py",
                  "line": 335
                }
              ]
            },
            {
              "name": "attendance_records",
              "file": "admin_core.py",
              "line": 2274,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 310
                },
                {
                  "file": "init_db.py",
                  "line": 469
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 2263,
              "function": "admin_records_overview"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/missed-queries",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 1949,
          "function": "get_missed_queries",
          "tables": [
            {
              "name": "search_logs",
              "file": "app.py",
              "line": 1951,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2308
                },
                {
                  "file": "init_db.py",
                  "line": 442
                }
              ]
            },
            {
              "name": "search_feedback",
              "file": "app.py",
              "line": 1952,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2283
                },
                {
                  "file": "init_db.py",
                  "line": 288
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 1949,
              "function": "get_missed_queries"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/search-stats",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 1981,
          "function": "get_search_stats",
          "tables": [
            {
              "name": "search_logs",
              "file": "app.py",
              "line": 1986,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2308
                },
                {
                  "file": "init_db.py",
                  "line": 442
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 1981,
              "function": "get_search_stats"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/unmatched-queries",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 2006,
          "function": "get_unmatched_queries",
          "tables": [
            {
              "name": "unmatched_queries",
              "file": "app.py",
              "line": 1786,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3721
                },
                {
                  "file": "init_db.py",
                  "line": 273
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 2006,
              "function": "get_unmatched_queries"
            },
            {
              "file": "app.py",
              "line": 1785,
              "function": "load_unmatched_queries"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/unmatched-queries/convert-synonym",
          "methods": [
            "POST"
          ],
          "file": "app.py",
          "line": 2012,
          "function": "convert_unmatched_to_synonym",
          "tables": [
            {
              "name": "unmatched_queries",
              "file": "app.py",
              "line": 2032,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3721
                },
                {
                  "file": "init_db.py",
                  "line": 273
                }
              ]
            },
            {
              "name": "synonym_dictionary",
              "file": "app.py",
              "line": 3412,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 2012,
              "function": "convert_unmatched_to_synonym"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 3408,
              "function": "add_synonym"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/audit-logs",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 2047,
          "function": "get_audit_logs",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 2049,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 2047,
              "function": "get_audit_logs"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/self-check",
          "methods": [
            "POST"
          ],
          "file": "app.py",
          "line": 2066,
          "function": "run_self_check",
          "tables": [],
          "files": [
            {
              "file": "app.py",
              "line": 2066,
              "function": "run_self_check"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/visitor-logs",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 2096,
          "function": "get_visitor_logs",
          "tables": [
            {
              "name": "visitor_logs",
              "file": "app.py",
              "line": 2076,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3911
                },
                {
                  "file": "init_db.py",
                  "line": 335
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 2096,
              "function": "get_visitor_logs"
            },
            {
              "file": "app.py",
              "line": 2083,
              "function": "mask_phone"
            },
            {
              "file": "app.py",
              "line": 2073,
              "function": "load_visitor_logs"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 2088,
              "function": "_visitor_days"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/visitor-logs/export.csv",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 2120,
          "function": "export_visitor_logs",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "visitor_logs",
              "file": "app.py",
              "line": 2076,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3911
                },
                {
                  "file": "init_db.py",
                  "line": 335
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 2120,
              "function": "export_visitor_logs"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 2073,
              "function": "load_visitor_logs"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 2088,
              "function": "_visitor_days"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/search-feedback/stats",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 2135,
          "function": "get_search_feedback_stats",
          "tables": [
            {
              "name": "search_feedback",
              "file": "app.py",
              "line": 2137,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2283
                },
                {
                  "file": "init_db.py",
                  "line": 288
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 2135,
              "function": "get_search_feedback_stats"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/faq",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 3742,
          "function": "list_visitor_faq",
          "tables": [],
          "files": [
            {
              "file": "app.py",
              "line": 3742,
              "function": "list_visitor_faq"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/health",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 4404,
          "function": "health_check",
          "tables": [],
          "files": [
            {
              "file": "app.py",
              "line": 4404,
              "function": "health_check"
            },
            {
              "file": "app.py",
              "line": 235,
              "function": "is_db_available"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/stats",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 4424,
          "function": "get_stats",
          "tables": [
            {
              "name": "unmatched_queries",
              "file": "app.py",
              "line": 1786,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3721
                },
                {
                  "file": "init_db.py",
                  "line": 273
                }
              ]
            },
            {
              "name": "checklist_items",
              "file": "app.py",
              "line": 2944,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 929
                },
                {
                  "file": "init_db.py",
                  "line": 213
                }
              ]
            },
            {
              "name": "synonym_dictionary",
              "file": "app.py",
              "line": 3405,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            },
            {
              "name": "knowledge_base",
              "file": "app.py",
              "line": 3469,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1765
                },
                {
                  "file": "init_db.py",
                  "line": 181
                }
              ]
            },
            {
              "name": "knowledge_categories",
              "file": "app.py",
              "line": 3469,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1795
                },
                {
                  "file": "init_db.py",
                  "line": 152
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 4424,
              "function": "get_stats"
            },
            {
              "file": "app.py",
              "line": 235,
              "function": "is_db_available"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 1785,
              "function": "load_unmatched_queries"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 2942,
              "function": "load_checklists"
            },
            {
              "file": "app.py",
              "line": 3403,
              "function": "load_synonyms"
            },
            {
              "file": "app.py",
              "line": 3466,
              "function": "load_rules"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/student/moodle/link",
          "methods": [
            "POST",
            "DELETE"
          ],
          "file": "app.py",
          "line": 4617,
          "function": "link_moodle",
          "tables": [],
          "files": [
            {
              "file": "app.py",
              "line": 4617,
              "function": "link_moodle"
            },
            {
              "file": "moodle_sync/client.py",
              "line": 46,
              "function": "MoodleClient"
            },
            {
              "file": "moodle_sync/client.py",
              "line": 15,
              "function": "MoodleError"
            },
            {
              "file": "moodle_sync/client.py",
              "line": 23,
              "function": "_post"
            },
            {
              "file": "moodle_sync/client.py",
              "line": 35,
              "function": "get_token"
            },
            {
              "file": "moodle_sync/assignments.py",
              "line": 85,
              "function": "clear_cache"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/staff/alerts",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 4988,
          "function": "staff_alerts",
          "tables": [
            {
              "name": "student_privacy_settings",
              "file": "app.py",
              "line": 3065,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3397
                },
                {
                  "file": "init_db.py",
                  "line": 303
                }
              ]
            },
            {
              "name": "student_credits",
              "file": "app.py",
              "line": 2182,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2454
                },
                {
                  "file": "init_db.py",
                  "line": 104
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 215,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 223,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "announcement_reads",
              "file": "dashboard/sources.py",
              "line": 237,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 234
                },
                {
                  "file": "init_db.py",
                  "line": 535
                }
              ]
            },
            {
              "name": "assignments",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 258
                },
                {
                  "file": "init_db.py",
                  "line": 546
                }
              ]
            },
            {
              "name": "assignment_submissions",
              "file": "dashboard/sources.py",
              "line": 243,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 287
                },
                {
                  "file": "init_db.py",
                  "line": 561
                }
              ]
            },
            {
              "name": "class_schedule",
              "file": "dashboard/sources.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1188
                },
                {
                  "file": "init_db.py",
                  "line": 489
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 192,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "announcements",
              "file": "dashboard/sources.py",
              "line": 234,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 205
                },
                {
                  "file": "init_db.py",
                  "line": 522
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 273,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 287,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 301,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 315,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 324,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "leave_requests",
              "file": "dashboard/sources.py",
              "line": 332,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1821
                },
                {
                  "file": "init_db.py",
                  "line": 572
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 4450,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 2670,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 4988,
              "function": "staff_alerts"
            },
            {
              "file": "app.py",
              "line": 3062,
              "function": "load_privacy_settings"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 3149,
              "function": "compute_early_warning"
            },
            {
              "file": "app.py",
              "line": 2173,
              "function": "load_course_map"
            },
            {
              "file": "app.py",
              "line": 2206,
              "function": "summarize_credits"
            },
            {
              "file": "app.py",
              "line": 2179,
              "function": "load_student_credits"
            },
            {
              "file": "app.py",
              "line": 4584,
              "function": "get_dashboard_source"
            },
            {
              "file": "dashboard/sources.py",
              "line": 63,
              "function": "PersonalScheduleSnapshotSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 178,
              "function": "MySQLDashboardSource"
            },
            {
              "file": "dashboard/sources.py",
              "line": 81,
              "function": "_fmt"
            },
            {
              "file": "app.py",
              "line": 4449,
              "function": "list_students"
            },
            {
              "file": "app.py",
              "line": 4759,
              "function": "reviewable_student_ids"
            },
            {
              "file": "app.py",
              "line": 2669,
              "function": "_get_class_student_ids"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/conduct-settings",
          "methods": [
            "GET"
          ],
          "file": "conduct/__init__.py",
          "line": 496,
          "function": "get_settings",
          "tables": [
            {
              "name": "conduct_settings",
              "file": "conduct/__init__.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1278
                },
                {
                  "file": "init_db.py",
                  "line": 804
                }
              ]
            }
          ],
          "files": [
            {
              "file": "conduct/__init__.py",
              "line": 496,
              "function": "get_settings"
            },
            {
              "file": "conduct/__init__.py",
              "line": 87,
              "function": "load_rules"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "conduct/__init__.py",
              "line": 487,
              "function": "_settings_guard"
            },
            {
              "file": "conduct/__init__.py",
              "line": 72,
              "function": "_error"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/conduct-settings/preview",
          "methods": [
            "POST"
          ],
          "file": "conduct/__init__.py",
          "line": 505,
          "function": "preview_settings",
          "tables": [
            {
              "name": "conduct_settings",
              "file": "conduct/__init__.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1278
                },
                {
                  "file": "init_db.py",
                  "line": 804
                }
              ]
            },
            {
              "name": "conduct_evaluations",
              "file": "conduct/__init__.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1245
                },
                {
                  "file": "init_db.py",
                  "line": 790
                }
              ]
            },
            {
              "name": "conduct_records",
              "file": "conduct/__init__.py",
              "line": 181,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1260
                },
                {
                  "file": "init_db.py",
                  "line": 774
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 4450,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            }
          ],
          "files": [
            {
              "file": "conduct/__init__.py",
              "line": 505,
              "function": "preview_settings"
            },
            {
              "file": "conduct/__init__.py",
              "line": 87,
              "function": "load_rules"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "conduct/__init__.py",
              "line": 469,
              "function": "compare_rules"
            },
            {
              "file": "conduct/__init__.py",
              "line": 219,
              "function": "build_report"
            },
            {
              "file": "conduct/__init__.py",
              "line": 76,
              "function": "_semester_key"
            },
            {
              "file": "conduct/__init__.py",
              "line": 206,
              "function": "grade_cap"
            },
            {
              "file": "conduct/__init__.py",
              "line": 81,
              "function": "grade_of"
            },
            {
              "file": "conduct/__init__.py",
              "line": 200,
              "function": "merit_offset"
            },
            {
              "file": "app.py",
              "line": 5226,
              "function": "term_of"
            },
            {
              "file": "app.py",
              "line": 1262,
              "function": "current_academic_term"
            },
            {
              "file": "conduct/__init__.py",
              "line": 189,
              "function": "load_evaluations"
            },
            {
              "file": "conduct/__init__.py",
              "line": 179,
              "function": "load_records"
            },
            {
              "file": "app.py",
              "line": 4449,
              "function": "list_students"
            },
            {
              "file": "conduct/__init__.py",
              "line": 72,
              "function": "_error"
            },
            {
              "file": "conduct/__init__.py",
              "line": 124,
              "function": "validate_rules"
            },
            {
              "file": "conduct/__init__.py",
              "line": 114,
              "function": "_number"
            },
            {
              "file": "conduct/__init__.py",
              "line": 487,
              "function": "_settings_guard"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/admin/conduct-settings",
          "methods": [
            "PUT"
          ],
          "file": "conduct/__init__.py",
          "line": 518,
          "function": "update_settings",
          "tables": [
            {
              "name": "conduct_settings",
              "file": "conduct/__init__.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1278
                },
                {
                  "file": "init_db.py",
                  "line": 804
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "conduct_settings",
              "file": "conduct/__init__.py",
              "line": 171,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1278
                },
                {
                  "file": "init_db.py",
                  "line": 804
                }
              ]
            },
            {
              "name": "conduct_evaluations",
              "file": "conduct/__init__.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1245
                },
                {
                  "file": "init_db.py",
                  "line": 790
                }
              ]
            },
            {
              "name": "conduct_records",
              "file": "conduct/__init__.py",
              "line": 181,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1260
                },
                {
                  "file": "init_db.py",
                  "line": 774
                }
              ]
            },
            {
              "name": "students",
              "file": "app.py",
              "line": 4450,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            }
          ],
          "files": [
            {
              "file": "conduct/__init__.py",
              "line": 518,
              "function": "update_settings"
            },
            {
              "file": "conduct/__init__.py",
              "line": 87,
              "function": "load_rules"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "conduct/__init__.py",
              "line": 72,
              "function": "_error"
            },
            {
              "file": "conduct/__init__.py",
              "line": 124,
              "function": "validate_rules"
            },
            {
              "file": "conduct/__init__.py",
              "line": 114,
              "function": "_number"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "conduct/__init__.py",
              "line": 167,
              "function": "save_rules"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "conduct/__init__.py",
              "line": 469,
              "function": "compare_rules"
            },
            {
              "file": "conduct/__init__.py",
              "line": 219,
              "function": "build_report"
            },
            {
              "file": "conduct/__init__.py",
              "line": 76,
              "function": "_semester_key"
            },
            {
              "file": "conduct/__init__.py",
              "line": 206,
              "function": "grade_cap"
            },
            {
              "file": "conduct/__init__.py",
              "line": 81,
              "function": "grade_of"
            },
            {
              "file": "conduct/__init__.py",
              "line": 200,
              "function": "merit_offset"
            },
            {
              "file": "app.py",
              "line": 5226,
              "function": "term_of"
            },
            {
              "file": "app.py",
              "line": 1262,
              "function": "current_academic_term"
            },
            {
              "file": "conduct/__init__.py",
              "line": 189,
              "function": "load_evaluations"
            },
            {
              "file": "conduct/__init__.py",
              "line": 179,
              "function": "load_records"
            },
            {
              "file": "app.py",
              "line": 4449,
              "function": "list_students"
            },
            {
              "file": "conduct/__init__.py",
              "line": 487,
              "function": "_settings_guard"
            }
          ],
          "storage": []
        }
      ],
      "frontend": [
        {
          "file": "static/admin-core.html",
          "line": 1459
        },
        {
          "file": "static/admin-core.html",
          "line": 2779
        },
        {
          "file": "static/admin-core.html",
          "line": 2831
        },
        {
          "file": "static/admin-core.html",
          "line": 2849
        },
        {
          "file": "static/admin-core.html",
          "line": 3010
        },
        {
          "file": "static/admin-core.html",
          "line": 3098
        },
        {
          "file": "static/admin-core.html",
          "line": 3104
        },
        {
          "file": "static/admin-core.html",
          "line": 3113
        },
        {
          "file": "static/admin-core.html",
          "line": 3126
        },
        {
          "file": "static/admin-core.html",
          "line": 3192
        },
        {
          "file": "static/admin-core.html",
          "line": 3203
        },
        {
          "file": "static/admin-core.html",
          "line": 3223
        },
        {
          "file": "static/admin-core.html",
          "line": 3280
        },
        {
          "file": "static/admin-core.html",
          "line": 3292
        },
        {
          "file": "static/admin-core.html",
          "line": 3326
        },
        {
          "file": "static/admin-core.html",
          "line": 3338
        },
        {
          "file": "static/admin-core.html",
          "line": 3370
        },
        {
          "file": "static/admin-core.html",
          "line": 3430
        },
        {
          "file": "static/admin-core.html",
          "line": 3462
        },
        {
          "file": "static/admin-core.html",
          "line": 3820
        },
        {
          "file": "static/admin-core.html",
          "line": 3930
        },
        {
          "file": "static/admin-core.html",
          "line": 3944
        },
        {
          "file": "static/admin-core.html",
          "line": 3984
        },
        {
          "file": "static/admin-core.html",
          "line": 4027
        },
        {
          "file": "static/admin-core.html",
          "line": 4053
        },
        {
          "file": "static/admin-core.html",
          "line": 4073
        },
        {
          "file": "static/admin.html",
          "line": 1566
        },
        {
          "file": "static/admin.html",
          "line": 3421
        },
        {
          "file": "static/admin.html",
          "line": 3484
        },
        {
          "file": "static/admin.html",
          "line": 3504
        },
        {
          "file": "static/admin.html",
          "line": 3786
        },
        {
          "file": "static/admin.html",
          "line": 3874
        },
        {
          "file": "static/admin.html",
          "line": 3880
        },
        {
          "file": "static/admin.html",
          "line": 3889
        },
        {
          "file": "static/admin.html",
          "line": 3902
        },
        {
          "file": "static/admin.html",
          "line": 3968
        },
        {
          "file": "static/admin.html",
          "line": 3979
        },
        {
          "file": "static/admin.html",
          "line": 3999
        },
        {
          "file": "static/admin.html",
          "line": 4071
        },
        {
          "file": "static/admin.html",
          "line": 4084
        },
        {
          "file": "static/admin.html",
          "line": 4118
        },
        {
          "file": "static/admin.html",
          "line": 4130
        },
        {
          "file": "static/admin.html",
          "line": 4162
        },
        {
          "file": "static/admin.html",
          "line": 4222
        },
        {
          "file": "static/admin.html",
          "line": 4254
        },
        {
          "file": "static/admin.html",
          "line": 4504
        },
        {
          "file": "static/admin.html",
          "line": 4506
        },
        {
          "file": "static/admin.html",
          "line": 4662
        },
        {
          "file": "static/admin.html",
          "line": 4772
        },
        {
          "file": "static/admin.html",
          "line": 4786
        },
        {
          "file": "static/admin.html",
          "line": 4828
        },
        {
          "file": "static/admin.html",
          "line": 4871
        },
        {
          "file": "static/admin.html",
          "line": 4897
        },
        {
          "file": "static/admin.html",
          "line": 4917
        },
        {
          "file": "static/index.html",
          "line": 3148
        },
        {
          "file": "static/index.html",
          "line": 3173
        },
        {
          "file": "static/staff-admin.html",
          "line": 2873
        },
        {
          "file": "static/staff-admin.html",
          "line": 2946
        },
        {
          "file": "static/staff-admin.html",
          "line": 2966
        },
        {
          "file": "static/staff-admin.html",
          "line": 3248
        },
        {
          "file": "static/staff-admin.html",
          "line": 3336
        },
        {
          "file": "static/staff-admin.html",
          "line": 3342
        },
        {
          "file": "static/staff-admin.html",
          "line": 3351
        },
        {
          "file": "static/staff-admin.html",
          "line": 3364
        },
        {
          "file": "static/staff-admin.html",
          "line": 3430
        },
        {
          "file": "static/staff-admin.html",
          "line": 3441
        },
        {
          "file": "static/staff-admin.html",
          "line": 3461
        },
        {
          "file": "static/staff-admin.html",
          "line": 3533
        },
        {
          "file": "static/staff-admin.html",
          "line": 3546
        },
        {
          "file": "static/staff-admin.html",
          "line": 3580
        },
        {
          "file": "static/staff-admin.html",
          "line": 3592
        },
        {
          "file": "static/staff-admin.html",
          "line": 3624
        },
        {
          "file": "static/staff-admin.html",
          "line": 3750
        },
        {
          "file": "static/staff-admin.html",
          "line": 3752
        },
        {
          "file": "static/staff-admin.html",
          "line": 3908
        },
        {
          "file": "static/staff-admin.html",
          "line": 4018
        },
        {
          "file": "static/staff-admin.html",
          "line": 4032
        },
        {
          "file": "static/staff-admin.html",
          "line": 4074
        },
        {
          "file": "static/staff-admin.html",
          "line": 4117
        },
        {
          "file": "static/staff-admin.html",
          "line": 4143
        },
        {
          "file": "static/staff-admin.html",
          "line": 4163
        },
        {
          "file": "static/js/admin-core.js",
          "line": 90
        },
        {
          "file": "static/js/admin-core.js",
          "line": 292
        },
        {
          "file": "static/js/admin-core.js",
          "line": 637
        },
        {
          "file": "static/js/admin-core.js",
          "line": 640
        },
        {
          "file": "static/js/admin-core.js",
          "line": 663
        },
        {
          "file": "static/js/admin-core.js",
          "line": 684
        },
        {
          "file": "static/js/admin-core.js",
          "line": 742
        },
        {
          "file": "static/js/admin-core.js",
          "line": 810
        },
        {
          "file": "static/js/admin-core.js",
          "line": 852
        },
        {
          "file": "static/js/admin-core.js",
          "line": 869
        },
        {
          "file": "static/js/admin-core.js",
          "line": 895
        },
        {
          "file": "static/js/admin-core.js",
          "line": 906
        },
        {
          "file": "static/js/admin-core.js",
          "line": 941
        },
        {
          "file": "static/js/admin-core.js",
          "line": 956
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1069
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1072
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1089
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1128
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1272
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1275
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1293
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1308
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1410
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1413
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1425
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1440
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1544
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1547
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1564
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1584
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1666
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1669
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1681
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1705
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1816
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1875
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1930
        },
        {
          "file": "static/js/admin-core.js",
          "line": 1977
        },
        {
          "file": "static/js/admin-core.js",
          "line": 2028
        },
        {
          "file": "static/js/admin-core.js",
          "line": 2117
        },
        {
          "file": "static/js/admin-core.js",
          "line": 2457
        },
        {
          "file": "static/js/admin-core.js",
          "line": 2505
        },
        {
          "file": "static/js/admin-core.js",
          "line": 2629
        },
        {
          "file": "static/js/admin-core.js",
          "line": 2695
        },
        {
          "file": "static/js/admin-core.js",
          "line": 2806
        },
        {
          "file": "static/js/admin-core.js",
          "line": 2821
        },
        {
          "file": "static/js/admin-core.js",
          "line": 2840
        },
        {
          "file": "static/js/admin-core.js",
          "line": 2942
        },
        {
          "file": "static/js/admin-core.js",
          "line": 2956
        },
        {
          "file": "static/js/admin-core.js",
          "line": 2980
        },
        {
          "file": "static/js/admin-core.js",
          "line": 3072
        },
        {
          "file": "static/js/admin-core.js",
          "line": 3085
        },
        {
          "file": "static/js/admin-core.js",
          "line": 3153
        },
        {
          "file": "static/js/admin-core.js",
          "line": 3166
        },
        {
          "file": "static/js/admin-core.js",
          "line": 3221
        },
        {
          "file": "static/js/admin-core.js",
          "line": 3235
        },
        {
          "file": "static/js/campus-features.js",
          "line": 1588
        },
        {
          "file": "static/js/campus-life.js",
          "line": 140
        },
        {
          "file": "static/js/campus-life.js",
          "line": 149
        },
        {
          "file": "static/js/campus-shell.js",
          "line": 626
        },
        {
          "file": "static/js/campus-shell.js",
          "line": 795
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 64
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 69
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 344
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 410
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 1025
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 1101
        },
        {
          "file": "static/js/staff-hub.js",
          "line": 1118
        }
      ]
    },
    {
      "id": "other",
      "name": "其他校園服務端點",
      "group": "系統",
      "summary": "依下方端點查看各項服務的實際處理程式。",
      "routes": [
        {
          "url": "/api/account/forgot-password",
          "methods": [
            "POST"
          ],
          "file": "admin_core.py",
          "line": 1868,
          "function": "request_password_reset",
          "tables": [
            {
              "name": "users",
              "file": "admin_core.py",
              "line": 1879,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "password_reset_requests",
              "file": "admin_core.py",
              "line": 1881,
              "schema": [
                {
                  "file": "init_db.py",
                  "line": 360
                }
              ]
            }
          ],
          "files": [
            {
              "file": "admin_core.py",
              "line": 1868,
              "function": "request_password_reset"
            },
            {
              "file": "admin_core.py",
              "line": 1856,
              "function": "_forgot_password_too_many"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/user/seal",
          "methods": [
            "GET",
            "POST"
          ],
          "file": "app.py",
          "line": 151,
          "function": "user_seal_endpoint",
          "tables": [],
          "files": [
            {
              "file": "app.py",
              "line": 151,
              "function": "user_seal_endpoint"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/search",
          "methods": [
            "POST"
          ],
          "file": "app.py",
          "line": 1798,
          "function": "search_knowledge",
          "tables": [
            {
              "name": "synonym_dictionary",
              "file": "app.py",
              "line": 1812,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            },
            {
              "name": "knowledge_base",
              "file": "app.py",
              "line": 1816,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1765
                },
                {
                  "file": "init_db.py",
                  "line": 181
                }
              ]
            },
            {
              "name": "knowledge_categories",
              "file": "app.py",
              "line": 1816,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1795
                },
                {
                  "file": "init_db.py",
                  "line": 152
                }
              ]
            },
            {
              "name": "search_logs",
              "file": "app.py",
              "line": 1712,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2308
                },
                {
                  "file": "init_db.py",
                  "line": 442
                }
              ]
            },
            {
              "name": "unmatched_queries",
              "file": "app.py",
              "line": 1761,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3721
                },
                {
                  "file": "init_db.py",
                  "line": 273
                }
              ]
            },
            {
              "name": "checklist_items",
              "file": "app.py",
              "line": 2944,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 929
                },
                {
                  "file": "init_db.py",
                  "line": 213
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 1798,
              "function": "search_knowledge"
            },
            {
              "file": "app.py",
              "line": 242,
              "function": "format_updated_at"
            },
            {
              "file": "app.py",
              "line": 1706,
              "function": "log_search"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 1757,
              "function": "record_unmatched_query"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 2942,
              "function": "load_checklists"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/feedback",
          "methods": [
            "POST"
          ],
          "file": "app.py",
          "line": 1906,
          "function": "submit_search_feedback",
          "tables": [
            {
              "name": "search_feedback",
              "file": "app.py",
              "line": 1928,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2283
                },
                {
                  "file": "init_db.py",
                  "line": 288
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 1906,
              "function": "submit_search_feedback"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/search/feedback",
          "methods": [
            "POST"
          ],
          "file": "app.py",
          "line": 1906,
          "function": "submit_search_feedback",
          "tables": [
            {
              "name": "search_feedback",
              "file": "app.py",
              "line": 1928,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2283
                },
                {
                  "file": "init_db.py",
                  "line": 288
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 1906,
              "function": "submit_search_feedback"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/categories",
          "methods": [
            "GET"
          ],
          "file": "app.py",
          "line": 3271,
          "function": "get_categories",
          "tables": [
            {
              "name": "knowledge_categories",
              "file": "app.py",
              "line": 3267,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1795
                },
                {
                  "file": "init_db.py",
                  "line": 152
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 3271,
              "function": "get_categories"
            },
            {
              "file": "app.py",
              "line": 3265,
              "function": "load_knowledge_categories"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/synonyms",
          "methods": [
            "GET",
            "POST"
          ],
          "file": "app.py",
          "line": 3425,
          "function": "manage_synonyms",
          "tables": [
            {
              "name": "synonym_dictionary",
              "file": "app.py",
              "line": 3405,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            },
            {
              "name": "synonym_dictionary",
              "file": "app.py",
              "line": 3412,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 3425,
              "function": "manage_synonyms"
            },
            {
              "file": "app.py",
              "line": 3403,
              "function": "load_synonyms"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 3408,
              "function": "add_synonym"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 296,
              "function": "write_roles_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/synonyms/<int:synonym_id>",
          "methods": [
            "DELETE"
          ],
          "file": "app.py",
          "line": 3448,
          "function": "delete_synonym",
          "tables": [
            {
              "name": "synonym_dictionary",
              "file": "app.py",
              "line": 3454,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            },
            {
              "name": "synonym_dictionary",
              "file": "app.py",
              "line": 3405,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3605
                },
                {
                  "file": "init_db.py",
                  "line": 200
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 3448,
              "function": "delete_synonym"
            },
            {
              "file": "app.py",
              "line": 3403,
              "function": "load_synonyms"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/rules",
          "methods": [
            "GET",
            "POST"
          ],
          "file": "app.py",
          "line": 3503,
          "function": "manage_rules",
          "tables": [
            {
              "name": "knowledge_base",
              "file": "app.py",
              "line": 3514,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1765
                },
                {
                  "file": "init_db.py",
                  "line": 181
                }
              ]
            },
            {
              "name": "knowledge_base",
              "file": "app.py",
              "line": 3469,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1765
                },
                {
                  "file": "init_db.py",
                  "line": 181
                }
              ]
            },
            {
              "name": "knowledge_categories",
              "file": "app.py",
              "line": 3469,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1795
                },
                {
                  "file": "init_db.py",
                  "line": 152
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "knowledge_categories",
              "file": "app.py",
              "line": 3267,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1795
                },
                {
                  "file": "init_db.py",
                  "line": 152
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 3503,
              "function": "manage_rules"
            },
            {
              "file": "app.py",
              "line": 3466,
              "function": "load_rules"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 3473,
              "function": "parse_rule_payload"
            },
            {
              "file": "app.py",
              "line": 3265,
              "function": "load_knowledge_categories"
            },
            {
              "file": "app.py",
              "line": 296,
              "function": "write_roles_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/rules/<int:rule_id>",
          "methods": [
            "PUT",
            "DELETE"
          ],
          "file": "app.py",
          "line": 3530,
          "function": "update_or_delete_rule",
          "tables": [
            {
              "name": "knowledge_base",
              "file": "app.py",
              "line": 3539,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1765
                },
                {
                  "file": "init_db.py",
                  "line": 181
                }
              ]
            },
            {
              "name": "knowledge_base",
              "file": "app.py",
              "line": 3552,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1765
                },
                {
                  "file": "init_db.py",
                  "line": 181
                }
              ]
            },
            {
              "name": "knowledge_base",
              "file": "app.py",
              "line": 3469,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1765
                },
                {
                  "file": "init_db.py",
                  "line": 181
                }
              ]
            },
            {
              "name": "knowledge_categories",
              "file": "app.py",
              "line": 3469,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1795
                },
                {
                  "file": "init_db.py",
                  "line": 152
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "knowledge_categories",
              "file": "app.py",
              "line": 3267,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1795
                },
                {
                  "file": "init_db.py",
                  "line": 152
                }
              ]
            }
          ],
          "files": [
            {
              "file": "app.py",
              "line": 3530,
              "function": "update_or_delete_rule"
            },
            {
              "file": "app.py",
              "line": 3466,
              "function": "load_rules"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 3473,
              "function": "parse_rule_payload"
            },
            {
              "file": "app.py",
              "line": 3265,
              "function": "load_knowledge_categories"
            },
            {
              "file": "app.py",
              "line": 280,
              "function": "role_required"
            },
            {
              "file": "app.py",
              "line": 260,
              "function": "_expand_roles"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/applications/form/<int:item_id>",
          "methods": [
            "GET"
          ],
          "file": "applications/__init__.py",
          "line": 428,
          "function": "application_form",
          "tables": [
            {
              "name": "checklist_items",
              "file": "app.py",
              "line": 2944,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 929
                },
                {
                  "file": "init_db.py",
                  "line": 213
                }
              ]
            }
          ],
          "files": [
            {
              "file": "applications/__init__.py",
              "line": 428,
              "function": "application_form"
            },
            {
              "file": "applications/__init__.py",
              "line": 208,
              "function": "_error"
            },
            {
              "file": "applications/__init__.py",
              "line": 414,
              "function": "_find_item"
            },
            {
              "file": "app.py",
              "line": 2942,
              "function": "load_checklists"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/applications/mine",
          "methods": [
            "GET"
          ],
          "file": "applications/__init__.py",
          "line": 445,
          "function": "my_applications",
          "tables": [
            {
              "name": "online_applications",
              "file": "applications/__init__.py",
              "line": 240,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2085
                },
                {
                  "file": "init_db.py",
                  "line": 735
                }
              ]
            }
          ],
          "files": [
            {
              "file": "applications/__init__.py",
              "line": 445,
              "function": "my_applications"
            },
            {
              "file": "applications/__init__.py",
              "line": 403,
              "function": "is_past_retention"
            },
            {
              "file": "applications/__init__.py",
              "line": 391,
              "function": "retention"
            },
            {
              "file": "applications/__init__.py",
              "line": 384,
              "function": "_add_months"
            },
            {
              "file": "applications/__init__.py",
              "line": 236,
              "function": "load_applications"
            },
            {
              "file": "applications/__init__.py",
              "line": 218,
              "function": "_row_to_app"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "applications/__init__.py",
              "line": 333,
              "function": "describe"
            },
            {
              "file": "applications/__init__.py",
              "line": 276,
              "function": "reviewer_label"
            },
            {
              "file": "applications/__init__.py",
              "line": 322,
              "function": "can_review"
            },
            {
              "file": "applications/__init__.py",
              "line": 305,
              "function": "stamps_of"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/applications",
          "methods": [
            "POST"
          ],
          "file": "applications/__init__.py",
          "line": 459,
          "function": "submit_application",
          "tables": [
            {
              "name": "online_applications",
              "file": "applications/__init__.py",
              "line": 240,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2085
                },
                {
                  "file": "init_db.py",
                  "line": 735
                }
              ]
            },
            {
              "name": "checklist_items",
              "file": "app.py",
              "line": 2944,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 929
                },
                {
                  "file": "init_db.py",
                  "line": 213
                }
              ]
            },
            {
              "name": "online_applications",
              "file": "applications/__init__.py",
              "line": 252,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2085
                },
                {
                  "file": "init_db.py",
                  "line": 735
                }
              ]
            },
            {
              "name": "online_applications",
              "file": "applications/__init__.py",
              "line": 520,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2085
                },
                {
                  "file": "init_db.py",
                  "line": 735
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "applications/__init__.py",
              "line": 459,
              "function": "submit_application"
            },
            {
              "file": "applications/__init__.py",
              "line": 333,
              "function": "describe"
            },
            {
              "file": "applications/__init__.py",
              "line": 276,
              "function": "reviewer_label"
            },
            {
              "file": "applications/__init__.py",
              "line": 322,
              "function": "can_review"
            },
            {
              "file": "applications/__init__.py",
              "line": 391,
              "function": "retention"
            },
            {
              "file": "applications/__init__.py",
              "line": 384,
              "function": "_add_months"
            },
            {
              "file": "applications/__init__.py",
              "line": 305,
              "function": "stamps_of"
            },
            {
              "file": "applications/__init__.py",
              "line": 236,
              "function": "load_applications"
            },
            {
              "file": "applications/__init__.py",
              "line": 218,
              "function": "_row_to_app"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "applications/__init__.py",
              "line": 208,
              "function": "_error"
            },
            {
              "file": "applications/__init__.py",
              "line": 414,
              "function": "_find_item"
            },
            {
              "file": "app.py",
              "line": 2942,
              "function": "load_checklists"
            },
            {
              "file": "applications/__init__.py",
              "line": 251,
              "function": "get_application"
            },
            {
              "file": "applications/__init__.py",
              "line": 515,
              "function": "insert_application"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "applications/__init__.py",
              "line": 212,
              "function": "_now"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/applications/upload-options",
          "methods": [
            "GET"
          ],
          "file": "applications/__init__.py",
          "line": 539,
          "function": "upload_options",
          "tables": [],
          "files": [
            {
              "file": "applications/__init__.py",
              "line": 539,
              "function": "upload_options"
            },
            {
              "file": "applications/__init__.py",
              "line": 154,
              "function": "upload_form_code"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/applications/upload",
          "methods": [
            "POST"
          ],
          "file": "applications/__init__.py",
          "line": 610,
          "function": "submit_upload",
          "tables": [
            {
              "name": "online_applications",
              "file": "applications/__init__.py",
              "line": 252,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2085
                },
                {
                  "file": "init_db.py",
                  "line": 735
                }
              ]
            },
            {
              "name": "online_applications",
              "file": "applications/__init__.py",
              "line": 520,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2085
                },
                {
                  "file": "init_db.py",
                  "line": 735
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "applications/__init__.py",
              "line": 610,
              "function": "submit_upload"
            },
            {
              "file": "applications/__init__.py",
              "line": 251,
              "function": "get_application"
            },
            {
              "file": "applications/__init__.py",
              "line": 218,
              "function": "_row_to_app"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "applications/__init__.py",
              "line": 333,
              "function": "describe"
            },
            {
              "file": "applications/__init__.py",
              "line": 276,
              "function": "reviewer_label"
            },
            {
              "file": "applications/__init__.py",
              "line": 322,
              "function": "can_review"
            },
            {
              "file": "applications/__init__.py",
              "line": 391,
              "function": "retention"
            },
            {
              "file": "applications/__init__.py",
              "line": 384,
              "function": "_add_months"
            },
            {
              "file": "applications/__init__.py",
              "line": 305,
              "function": "stamps_of"
            },
            {
              "file": "applications/__init__.py",
              "line": 208,
              "function": "_error"
            },
            {
              "file": "applications/__init__.py",
              "line": 515,
              "function": "insert_application"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "applications/__init__.py",
              "line": 212,
              "function": "_now"
            },
            {
              "file": "applications/__init__.py",
              "line": 578,
              "function": "check_upload_files"
            },
            {
              "file": "applications/__init__.py",
              "line": 556,
              "function": "_check_one_file"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/applications/<int:app_id>/files/<int:index>",
          "methods": [
            "GET"
          ],
          "file": "applications/__init__.py",
          "line": 657,
          "function": "download_upload",
          "tables": [
            {
              "name": "online_applications",
              "file": "applications/__init__.py",
              "line": 252,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2085
                },
                {
                  "file": "init_db.py",
                  "line": 735
                }
              ]
            }
          ],
          "files": [
            {
              "file": "applications/__init__.py",
              "line": 657,
              "function": "download_upload"
            },
            {
              "file": "applications/__init__.py",
              "line": 310,
              "function": "can_view"
            },
            {
              "file": "applications/__init__.py",
              "line": 208,
              "function": "_error"
            },
            {
              "file": "applications/__init__.py",
              "line": 408,
              "function": "_retention_error"
            },
            {
              "file": "applications/__init__.py",
              "line": 403,
              "function": "is_past_retention"
            },
            {
              "file": "applications/__init__.py",
              "line": 391,
              "function": "retention"
            },
            {
              "file": "applications/__init__.py",
              "line": 384,
              "function": "_add_months"
            },
            {
              "file": "applications/__init__.py",
              "line": 251,
              "function": "get_application"
            },
            {
              "file": "applications/__init__.py",
              "line": 218,
              "function": "_row_to_app"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/applications/<int:app_id>/withdraw",
          "methods": [
            "POST"
          ],
          "file": "applications/__init__.py",
          "line": 677,
          "function": "withdraw_application",
          "tables": [
            {
              "name": "online_applications",
              "file": "applications/__init__.py",
              "line": 262,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2085
                },
                {
                  "file": "init_db.py",
                  "line": 735
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "online_applications",
              "file": "applications/__init__.py",
              "line": 252,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2085
                },
                {
                  "file": "init_db.py",
                  "line": 735
                }
              ]
            }
          ],
          "files": [
            {
              "file": "applications/__init__.py",
              "line": 677,
              "function": "withdraw_application"
            },
            {
              "file": "applications/__init__.py",
              "line": 212,
              "function": "_now"
            },
            {
              "file": "applications/__init__.py",
              "line": 208,
              "function": "_error"
            },
            {
              "file": "applications/__init__.py",
              "line": 258,
              "function": "save_transition"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "applications/__init__.py",
              "line": 251,
              "function": "get_application"
            },
            {
              "file": "applications/__init__.py",
              "line": 218,
              "function": "_row_to_app"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/applications/review",
          "methods": [
            "GET"
          ],
          "file": "applications/__init__.py",
          "line": 697,
          "function": "review_list",
          "tables": [
            {
              "name": "online_applications",
              "file": "applications/__init__.py",
              "line": 240,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2085
                },
                {
                  "file": "init_db.py",
                  "line": 735
                }
              ]
            }
          ],
          "files": [
            {
              "file": "applications/__init__.py",
              "line": 697,
              "function": "review_list"
            },
            {
              "file": "applications/__init__.py",
              "line": 333,
              "function": "describe"
            },
            {
              "file": "applications/__init__.py",
              "line": 276,
              "function": "reviewer_label"
            },
            {
              "file": "applications/__init__.py",
              "line": 322,
              "function": "can_review"
            },
            {
              "file": "applications/__init__.py",
              "line": 391,
              "function": "retention"
            },
            {
              "file": "applications/__init__.py",
              "line": 384,
              "function": "_add_months"
            },
            {
              "file": "applications/__init__.py",
              "line": 305,
              "function": "stamps_of"
            },
            {
              "file": "applications/__init__.py",
              "line": 403,
              "function": "is_past_retention"
            },
            {
              "file": "applications/__init__.py",
              "line": 208,
              "function": "_error"
            },
            {
              "file": "applications/__init__.py",
              "line": 236,
              "function": "load_applications"
            },
            {
              "file": "applications/__init__.py",
              "line": 218,
              "function": "_row_to_app"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/applications/<int:app_id>/review",
          "methods": [
            "POST"
          ],
          "file": "applications/__init__.py",
          "line": 720,
          "function": "review_application",
          "tables": [
            {
              "name": "online_applications",
              "file": "applications/__init__.py",
              "line": 252,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2085
                },
                {
                  "file": "init_db.py",
                  "line": 735
                }
              ]
            },
            {
              "name": "online_applications",
              "file": "applications/__init__.py",
              "line": 262,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2085
                },
                {
                  "file": "init_db.py",
                  "line": 735
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "applications/__init__.py",
              "line": 720,
              "function": "review_application"
            },
            {
              "file": "applications/__init__.py",
              "line": 251,
              "function": "get_application"
            },
            {
              "file": "applications/__init__.py",
              "line": 218,
              "function": "_row_to_app"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "applications/__init__.py",
              "line": 276,
              "function": "reviewer_label"
            },
            {
              "file": "applications/__init__.py",
              "line": 333,
              "function": "describe"
            },
            {
              "file": "applications/__init__.py",
              "line": 322,
              "function": "can_review"
            },
            {
              "file": "applications/__init__.py",
              "line": 391,
              "function": "retention"
            },
            {
              "file": "applications/__init__.py",
              "line": 384,
              "function": "_add_months"
            },
            {
              "file": "applications/__init__.py",
              "line": 305,
              "function": "stamps_of"
            },
            {
              "file": "app.py",
              "line": 5201,
              "function": "notify_student"
            },
            {
              "file": "attendance/notify.py",
              "line": 73,
              "function": "get_mailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 32,
              "function": "ConsoleMailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 46,
              "function": "SmtpMailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 27,
              "function": "campus_email"
            },
            {
              "file": "applications/__init__.py",
              "line": 208,
              "function": "_error"
            },
            {
              "file": "applications/__init__.py",
              "line": 258,
              "function": "save_transition"
            },
            {
              "file": "applications/__init__.py",
              "line": 212,
              "function": "_now"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "applications/__init__.py",
              "line": 299,
              "function": "make_stamp"
            },
            {
              "file": "applications/__init__.py",
              "line": 281,
              "function": "stamp_code"
            },
            {
              "file": "applications/__init__.py",
              "line": 291,
              "function": "current_seal"
            },
            {
              "file": "applications/__init__.py",
              "line": 204,
              "function": "seal_store"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/applications/stamp/<code>",
          "methods": [
            "GET"
          ],
          "file": "applications/__init__.py",
          "line": 842,
          "function": "verify_stamp",
          "tables": [
            {
              "name": "online_applications",
              "file": "applications/__init__.py",
              "line": 240,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2085
                },
                {
                  "file": "init_db.py",
                  "line": 735
                }
              ]
            }
          ],
          "files": [
            {
              "file": "applications/__init__.py",
              "line": 842,
              "function": "verify_stamp"
            },
            {
              "file": "applications/__init__.py",
              "line": 820,
              "function": "lookup_stamp"
            },
            {
              "file": "applications/__init__.py",
              "line": 281,
              "function": "stamp_code"
            },
            {
              "file": "applications/__init__.py",
              "line": 305,
              "function": "stamps_of"
            },
            {
              "file": "applications/__init__.py",
              "line": 236,
              "function": "load_applications"
            },
            {
              "file": "applications/__init__.py",
              "line": 218,
              "function": "_row_to_app"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/seals/mine",
          "methods": [
            "GET"
          ],
          "file": "applications/__init__.py",
          "line": 864,
          "function": "my_seal",
          "tables": [],
          "files": [
            {
              "file": "applications/__init__.py",
              "line": 864,
              "function": "my_seal"
            },
            {
              "file": "applications/__init__.py",
              "line": 291,
              "function": "current_seal"
            },
            {
              "file": "applications/__init__.py",
              "line": 204,
              "function": "seal_store"
            },
            {
              "file": "applications/__init__.py",
              "line": 855,
              "function": "_seal_auth"
            },
            {
              "file": "applications/__init__.py",
              "line": 208,
              "function": "_error"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/seals/mine",
          "methods": [
            "POST"
          ],
          "file": "applications/__init__.py",
          "line": 908,
          "function": "upload_my_seal",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "user_seals",
              "file": "applications/__init__.py",
              "line": 884,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2106
                },
                {
                  "file": "init_db.py",
                  "line": 757
                }
              ]
            }
          ],
          "files": [
            {
              "file": "applications/__init__.py",
              "line": 908,
              "function": "upload_my_seal"
            },
            {
              "file": "applications/__init__.py",
              "line": 204,
              "function": "seal_store"
            },
            {
              "file": "applications/__init__.py",
              "line": 208,
              "function": "_error"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "applications/__init__.py",
              "line": 878,
              "function": "_sync_user_seal_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "applications/__init__.py",
              "line": 855,
              "function": "_seal_auth"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/seals/mine",
          "methods": [
            "DELETE"
          ],
          "file": "applications/__init__.py",
          "line": 928,
          "function": "reset_my_seal",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "user_seals",
              "file": "applications/__init__.py",
              "line": 900,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2106
                },
                {
                  "file": "init_db.py",
                  "line": 757
                }
              ]
            }
          ],
          "files": [
            {
              "file": "applications/__init__.py",
              "line": 928,
              "function": "reset_my_seal"
            },
            {
              "file": "applications/__init__.py",
              "line": 204,
              "function": "seal_store"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "applications/__init__.py",
              "line": 894,
              "function": "_deactivate_user_seal_db"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "applications/__init__.py",
              "line": 855,
              "function": "_seal_auth"
            },
            {
              "file": "applications/__init__.py",
              "line": 208,
              "function": "_error"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/seals/mine/image",
          "methods": [
            "GET"
          ],
          "file": "applications/__init__.py",
          "line": 939,
          "function": "my_seal_image",
          "tables": [],
          "files": [
            {
              "file": "applications/__init__.py",
              "line": 939,
              "function": "my_seal_image"
            },
            {
              "file": "applications/__init__.py",
              "line": 204,
              "function": "seal_store"
            },
            {
              "file": "applications/__init__.py",
              "line": 208,
              "function": "_error"
            },
            {
              "file": "applications/__init__.py",
              "line": 855,
              "function": "_seal_auth"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/seals/sign-link",
          "methods": [
            "POST"
          ],
          "file": "applications/__init__.py",
          "line": 969,
          "function": "create_sign_link",
          "tables": [],
          "files": [
            {
              "file": "applications/__init__.py",
              "line": 969,
              "function": "create_sign_link"
            },
            {
              "file": "applications/__init__.py",
              "line": 204,
              "function": "seal_store"
            },
            {
              "file": "applications/__init__.py",
              "line": 963,
              "function": "_sign_url"
            },
            {
              "file": "applications/__init__.py",
              "line": 855,
              "function": "_seal_auth"
            },
            {
              "file": "applications/__init__.py",
              "line": 208,
              "function": "_error"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/seals/sign-link/<token>/qr.svg",
          "methods": [
            "GET"
          ],
          "file": "applications/__init__.py",
          "line": 989,
          "function": "sign_link_qr",
          "tables": [],
          "files": [
            {
              "file": "applications/__init__.py",
              "line": 989,
              "function": "sign_link_qr"
            },
            {
              "file": "applications/__init__.py",
              "line": 963,
              "function": "_sign_url"
            },
            {
              "file": "applications/__init__.py",
              "line": 951,
              "function": "_qr_svg"
            },
            {
              "file": "applications/__init__.py",
              "line": 208,
              "function": "_error"
            },
            {
              "file": "applications/__init__.py",
              "line": 983,
              "function": "_own_token"
            },
            {
              "file": "applications/__init__.py",
              "line": 204,
              "function": "seal_store"
            },
            {
              "file": "applications/__init__.py",
              "line": 855,
              "function": "_seal_auth"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/seals/sign-link/<token>/status",
          "methods": [
            "GET"
          ],
          "file": "applications/__init__.py",
          "line": 1002,
          "function": "sign_link_status",
          "tables": [],
          "files": [
            {
              "file": "applications/__init__.py",
              "line": 1002,
              "function": "sign_link_status"
            },
            {
              "file": "applications/__init__.py",
              "line": 208,
              "function": "_error"
            },
            {
              "file": "applications/__init__.py",
              "line": 983,
              "function": "_own_token"
            },
            {
              "file": "applications/__init__.py",
              "line": 204,
              "function": "seal_store"
            },
            {
              "file": "applications/__init__.py",
              "line": 855,
              "function": "_seal_auth"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/assistant/students",
          "methods": [
            "GET"
          ],
          "file": "campus/admin_cases.py",
          "line": 516,
          "function": "assistant_students",
          "tables": [],
          "files": [
            {
              "file": "campus/admin_cases.py",
              "line": 516,
              "function": "assistant_students"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/events",
          "methods": [
            "GET"
          ],
          "file": "campus/events.py",
          "line": 147,
          "function": "list_events",
          "tables": [],
          "files": [
            {
              "file": "campus/events.py",
              "line": 147,
              "function": "list_events"
            },
            {
              "file": "campus/events.py",
              "line": 108,
              "function": "event_view"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/events/mine",
          "methods": [
            "GET"
          ],
          "file": "campus/events.py",
          "line": 178,
          "function": "my_registrations",
          "tables": [],
          "files": [
            {
              "file": "campus/events.py",
              "line": 178,
              "function": "my_registrations"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/events/<int:event_id>",
          "methods": [
            "GET"
          ],
          "file": "campus/events.py",
          "line": 198,
          "function": "get_event",
          "tables": [],
          "files": [
            {
              "file": "campus/events.py",
              "line": 198,
              "function": "get_event"
            },
            {
              "file": "campus/events.py",
              "line": 108,
              "function": "event_view"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/events",
          "methods": [
            "POST"
          ],
          "file": "campus/events.py",
          "line": 214,
          "function": "create_event",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/events.py",
              "line": 214,
              "function": "create_event"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/events.py",
              "line": 33,
              "function": "clean_event"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/events/<int:event_id>",
          "methods": [
            "PUT"
          ],
          "file": "campus/events.py",
          "line": 229,
          "function": "update_event",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/events.py",
              "line": 229,
              "function": "update_event"
            },
            {
              "file": "campus/events.py",
              "line": 33,
              "function": "clean_event"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/events/<int:event_id>",
          "methods": [
            "DELETE"
          ],
          "file": "campus/events.py",
          "line": 254,
          "function": "cancel_event",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/events.py",
              "line": 254,
              "function": "cancel_event"
            },
            {
              "file": "campus/events.py",
              "line": 140,
              "function": "_record_notified"
            },
            {
              "file": "campus/events.py",
              "line": 130,
              "function": "send_mail_safely"
            },
            {
              "file": "attendance/notify.py",
              "line": 73,
              "function": "get_mailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 32,
              "function": "ConsoleMailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 46,
              "function": "SmtpMailer"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/events/<int:event_id>/register",
          "methods": [
            "POST"
          ],
          "file": "campus/events.py",
          "line": 329,
          "function": "register_event",
          "tables": [],
          "files": [
            {
              "file": "campus/events.py",
              "line": 329,
              "function": "register_event"
            },
            {
              "file": "campus/events.py",
              "line": 276,
              "function": "_confirmation_email"
            },
            {
              "file": "campus/events.py",
              "line": 130,
              "function": "send_mail_safely"
            },
            {
              "file": "attendance/notify.py",
              "line": 73,
              "function": "get_mailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 32,
              "function": "ConsoleMailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 46,
              "function": "SmtpMailer"
            },
            {
              "file": "campus/events.py",
              "line": 140,
              "function": "_record_notified"
            },
            {
              "file": "campus/events.py",
              "line": 291,
              "function": "_add_registration"
            },
            {
              "file": "campus/events.py",
              "line": 84,
              "function": "clean_registration"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/events/<int:event_id>/registrations",
          "methods": [
            "POST"
          ],
          "file": "campus/events.py",
          "line": 348,
          "function": "add_registration",
          "tables": [],
          "files": [
            {
              "file": "campus/events.py",
              "line": 348,
              "function": "add_registration"
            },
            {
              "file": "campus/events.py",
              "line": 276,
              "function": "_confirmation_email"
            },
            {
              "file": "campus/events.py",
              "line": 130,
              "function": "send_mail_safely"
            },
            {
              "file": "attendance/notify.py",
              "line": 73,
              "function": "get_mailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 32,
              "function": "ConsoleMailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 46,
              "function": "SmtpMailer"
            },
            {
              "file": "campus/events.py",
              "line": 140,
              "function": "_record_notified"
            },
            {
              "file": "campus/events.py",
              "line": 291,
              "function": "_add_registration"
            },
            {
              "file": "campus/events.py",
              "line": 84,
              "function": "clean_registration"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/events/<int:event_id>/registrations/<int:reg_id>/cancel",
          "methods": [
            "POST"
          ],
          "file": "campus/events.py",
          "line": 382,
          "function": "cancel_registration",
          "tables": [],
          "files": [
            {
              "file": "campus/events.py",
              "line": 382,
              "function": "cancel_registration"
            },
            {
              "file": "campus/events.py",
              "line": 363,
              "function": "_promote_next_waitlisted"
            },
            {
              "file": "campus/events.py",
              "line": 372,
              "function": "_notify_promoted"
            },
            {
              "file": "campus/events.py",
              "line": 140,
              "function": "_record_notified"
            },
            {
              "file": "campus/events.py",
              "line": 130,
              "function": "send_mail_safely"
            },
            {
              "file": "attendance/notify.py",
              "line": 73,
              "function": "get_mailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 32,
              "function": "ConsoleMailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 46,
              "function": "SmtpMailer"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/events/<int:event_id>/registrations/<int:reg_id>",
          "methods": [
            "PUT"
          ],
          "file": "campus/events.py",
          "line": 413,
          "function": "edit_registration",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/events.py",
              "line": 413,
              "function": "edit_registration"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "campus/events.py",
              "line": 84,
              "function": "clean_registration"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/events/<int:event_id>/registrations/<int:reg_id>",
          "methods": [
            "DELETE"
          ],
          "file": "campus/events.py",
          "line": 437,
          "function": "delete_registration",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/events.py",
              "line": 437,
              "function": "delete_registration"
            },
            {
              "file": "campus/events.py",
              "line": 363,
              "function": "_promote_next_waitlisted"
            },
            {
              "file": "campus/events.py",
              "line": 372,
              "function": "_notify_promoted"
            },
            {
              "file": "campus/events.py",
              "line": 140,
              "function": "_record_notified"
            },
            {
              "file": "campus/events.py",
              "line": 130,
              "function": "send_mail_safely"
            },
            {
              "file": "attendance/notify.py",
              "line": 73,
              "function": "get_mailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 32,
              "function": "ConsoleMailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 46,
              "function": "SmtpMailer"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/events/<int:event_id>/registrations/<int:reg_id>/notify",
          "methods": [
            "POST"
          ],
          "file": "campus/events.py",
          "line": 458,
          "function": "notify_registration",
          "tables": [],
          "files": [
            {
              "file": "campus/events.py",
              "line": 458,
              "function": "notify_registration"
            },
            {
              "file": "campus/events.py",
              "line": 276,
              "function": "_confirmation_email"
            },
            {
              "file": "campus/events.py",
              "line": 130,
              "function": "send_mail_safely"
            },
            {
              "file": "attendance/notify.py",
              "line": 73,
              "function": "get_mailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 32,
              "function": "ConsoleMailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 46,
              "function": "SmtpMailer"
            },
            {
              "file": "campus/events.py",
              "line": 140,
              "function": "_record_notified"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/events/<int:event_id>/checkin",
          "methods": [
            "POST"
          ],
          "file": "campus/events.py",
          "line": 478,
          "function": "checkin",
          "tables": [],
          "files": [
            {
              "file": "campus/events.py",
              "line": 478,
              "function": "checkin"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/events/<int:event_id>/registrations/<int:reg_id>/qr.svg",
          "methods": [
            "GET"
          ],
          "file": "campus/events.py",
          "line": 498,
          "function": "registration_qr",
          "tables": [],
          "files": [
            {
              "file": "campus/events.py",
              "line": 498,
              "function": "registration_qr"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/events/<int:event_id>/registrations",
          "methods": [
            "GET"
          ],
          "file": "campus/events.py",
          "line": 522,
          "function": "list_registrations",
          "tables": [],
          "files": [
            {
              "file": "campus/events.py",
              "line": 522,
              "function": "list_registrations"
            },
            {
              "file": "campus/events.py",
              "line": 108,
              "function": "event_view"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/events/send-reminders",
          "methods": [
            "POST"
          ],
          "file": "campus/events.py",
          "line": 541,
          "function": "send_reminders",
          "tables": [],
          "files": [
            {
              "file": "campus/events.py",
              "line": 541,
              "function": "send_reminders"
            },
            {
              "file": "attendance/notify.py",
              "line": 73,
              "function": "get_mailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 32,
              "function": "ConsoleMailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 46,
              "function": "SmtpMailer"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/events/<int:event_id>/notify-custom",
          "methods": [
            "POST"
          ],
          "file": "campus/events.py",
          "line": 568,
          "function": "notify_custom",
          "tables": [
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/events.py",
              "line": 568,
              "function": "notify_custom"
            },
            {
              "file": "campus/events.py",
              "line": 140,
              "function": "_record_notified"
            },
            {
              "file": "campus/events.py",
              "line": 130,
              "function": "send_mail_safely"
            },
            {
              "file": "attendance/notify.py",
              "line": 73,
              "function": "get_mailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 32,
              "function": "ConsoleMailer"
            },
            {
              "file": "attendance/notify.py",
              "line": 46,
              "function": "SmtpMailer"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/campus/events/<int:event_id>/feedback",
          "methods": [
            "POST"
          ],
          "file": "campus/events.py",
          "line": 613,
          "function": "submit_feedback",
          "tables": [],
          "files": [
            {
              "file": "campus/events.py",
              "line": 613,
              "function": "submit_feedback"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/line/bind/start",
          "methods": [
            "POST"
          ],
          "file": "campus/line_binding.py",
          "line": 117,
          "function": "bind_start",
          "tables": [],
          "files": [
            {
              "file": "campus/line_binding.py",
              "line": 117,
              "function": "bind_start"
            },
            {
              "file": "campus/line_binding.py",
              "line": 102,
              "function": "_bindings"
            }
          ],
          "storage": [
            "data/campus_store.json → line_bind_codes",
            "data/campus_store.json → line_bindings"
          ]
        },
        {
          "url": "/api/line/bind/confirm",
          "methods": [
            "POST"
          ],
          "file": "campus/line_binding.py",
          "line": 136,
          "function": "bind_confirm",
          "tables": [],
          "files": [
            {
              "file": "campus/line_binding.py",
              "line": 136,
              "function": "bind_confirm"
            },
            {
              "file": "campus/line_binding.py",
              "line": 102,
              "function": "_bindings"
            },
            {
              "file": "campus/line_binding.py",
              "line": 80,
              "function": "verify_line_id_token"
            },
            {
              "file": "campus/line_binding.py",
              "line": 70,
              "function": "_liff_channel_ids"
            }
          ],
          "storage": [
            "data/campus_store.json → line_bind_codes",
            "data/campus_store.json → line_bindings"
          ]
        },
        {
          "url": "/api/line/unbind",
          "methods": [
            "POST"
          ],
          "file": "campus/line_binding.py",
          "line": 158,
          "function": "unbind",
          "tables": [],
          "files": [
            {
              "file": "campus/line_binding.py",
              "line": 158,
              "function": "unbind"
            },
            {
              "file": "campus/line_binding.py",
              "line": 102,
              "function": "_bindings"
            },
            {
              "file": "campus/line_binding.py",
              "line": 80,
              "function": "verify_line_id_token"
            },
            {
              "file": "campus/line_binding.py",
              "line": 70,
              "function": "_liff_channel_ids"
            }
          ],
          "storage": [
            "data/campus_store.json → line_bindings"
          ]
        },
        {
          "url": "/api/line/menu",
          "methods": [
            "GET",
            "PUT"
          ],
          "file": "campus/line_binding.py",
          "line": 170,
          "function": "line_menu",
          "tables": [
            {
              "name": "users",
              "file": "campus/line_binding.py",
              "line": 41,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "users",
              "file": "campus/line_binding.py",
              "line": 49,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/line_binding.py",
              "line": 170,
              "function": "line_menu"
            },
            {
              "file": "campus/line_binding.py",
              "line": 111,
              "function": "_id_token_from_request"
            },
            {
              "file": "campus/line_binding.py",
              "line": 55,
              "function": "_role_for_username"
            },
            {
              "file": "campus/line_binding.py",
              "line": 36,
              "function": "_user_record_for_username"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/line_binding.py",
              "line": 106,
              "function": "username_for_line_user"
            },
            {
              "file": "campus/line_binding.py",
              "line": 102,
              "function": "_bindings"
            },
            {
              "file": "campus/line_binding.py",
              "line": 80,
              "function": "verify_line_id_token"
            },
            {
              "file": "campus/line_binding.py",
              "line": 70,
              "function": "_liff_channel_ids"
            }
          ],
          "storage": [
            "data/campus_store.json → line_bindings"
          ]
        },
        {
          "url": "/api/line/schedule",
          "methods": [
            "GET"
          ],
          "file": "campus/line_binding.py",
          "line": 187,
          "function": "line_schedule",
          "tables": [
            {
              "name": "users",
              "file": "campus/line_binding.py",
              "line": 41,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "users",
              "file": "campus/line_binding.py",
              "line": 49,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/line_binding.py",
              "line": 187,
              "function": "line_schedule"
            },
            {
              "file": "campus/line_binding.py",
              "line": 36,
              "function": "_user_record_for_username"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/line_binding.py",
              "line": 111,
              "function": "_id_token_from_request"
            },
            {
              "file": "campus/line_binding.py",
              "line": 106,
              "function": "username_for_line_user"
            },
            {
              "file": "campus/line_binding.py",
              "line": 102,
              "function": "_bindings"
            },
            {
              "file": "campus/line_binding.py",
              "line": 80,
              "function": "verify_line_id_token"
            },
            {
              "file": "campus/line_binding.py",
              "line": 70,
              "function": "_liff_channel_ids"
            }
          ],
          "storage": [
            "data/campus_store.json → line_bindings"
          ]
        },
        {
          "url": "/api/line/notices",
          "methods": [
            "GET"
          ],
          "file": "campus/line_binding.py",
          "line": 224,
          "function": "line_notices",
          "tables": [
            {
              "name": "users",
              "file": "campus/line_binding.py",
              "line": 41,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "users",
              "file": "campus/line_binding.py",
              "line": 49,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/line_binding.py",
              "line": 224,
              "function": "line_notices"
            },
            {
              "file": "campus/line_binding.py",
              "line": 36,
              "function": "_user_record_for_username"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/line_binding.py",
              "line": 111,
              "function": "_id_token_from_request"
            },
            {
              "file": "campus/line_binding.py",
              "line": 106,
              "function": "username_for_line_user"
            },
            {
              "file": "campus/line_binding.py",
              "line": 102,
              "function": "_bindings"
            },
            {
              "file": "campus/line_binding.py",
              "line": 80,
              "function": "verify_line_id_token"
            },
            {
              "file": "campus/line_binding.py",
              "line": 70,
              "function": "_liff_channel_ids"
            }
          ],
          "storage": [
            "data/campus_store.json → line_bindings"
          ]
        },
        {
          "url": "/api/line/todo",
          "methods": [
            "GET"
          ],
          "file": "campus/line_binding.py",
          "line": 317,
          "function": "line_todo",
          "tables": [
            {
              "name": "users",
              "file": "campus/line_binding.py",
              "line": 261,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            },
            {
              "name": "users",
              "file": "campus/line_binding.py",
              "line": 269,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 3752
                },
                {
                  "file": "init_db.py",
                  "line": 66
                }
              ]
            }
          ],
          "files": [
            {
              "file": "campus/line_binding.py",
              "line": 317,
              "function": "line_todo"
            },
            {
              "file": "campus/line_binding.py",
              "line": 304,
              "function": "_teacher_today_classes"
            },
            {
              "file": "campus/line_binding.py",
              "line": 111,
              "function": "_id_token_from_request"
            },
            {
              "file": "campus/line_binding.py",
              "line": 275,
              "function": "_staff_alerts_for"
            },
            {
              "file": "campus/line_binding.py",
              "line": 258,
              "function": "_full_user_record"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "campus/line_binding.py",
              "line": 106,
              "function": "username_for_line_user"
            },
            {
              "file": "campus/line_binding.py",
              "line": 102,
              "function": "_bindings"
            },
            {
              "file": "campus/line_binding.py",
              "line": 80,
              "function": "verify_line_id_token"
            },
            {
              "file": "campus/line_binding.py",
              "line": 70,
              "function": "_liff_channel_ids"
            }
          ],
          "storage": [
            "data/campus_store.json → line_bindings"
          ]
        },
        {
          "url": "/api/line/oa",
          "methods": [
            "GET"
          ],
          "file": "campus/line_binding.py",
          "line": 356,
          "function": "line_oa",
          "tables": [],
          "files": [
            {
              "file": "campus/line_binding.py",
              "line": 356,
              "function": "line_oa"
            },
            {
              "file": "campus/line_binding.py",
              "line": 350,
              "function": "_oa_id"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/line/oa-qr.svg",
          "methods": [
            "GET"
          ],
          "file": "campus/line_binding.py",
          "line": 364,
          "function": "line_oa_qr",
          "tables": [],
          "files": [
            {
              "file": "campus/line_binding.py",
              "line": 364,
              "function": "line_oa_qr"
            },
            {
              "file": "campus/line_binding.py",
              "line": 350,
              "function": "_oa_id"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/line/demo-status",
          "methods": [
            "GET"
          ],
          "file": "campus/line_notifications.py",
          "line": 48,
          "function": "line_demo_status",
          "tables": [],
          "files": [
            {
              "file": "campus/line_notifications.py",
              "line": 48,
              "function": "line_demo_status"
            },
            {
              "file": "campus/line_notifications.py",
              "line": 26,
              "function": "demo_ready"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/line/demo-send",
          "methods": [
            "POST"
          ],
          "file": "campus/line_notifications.py",
          "line": 54,
          "function": "line_demo_send",
          "tables": [],
          "files": [
            {
              "file": "campus/line_notifications.py",
              "line": 54,
              "function": "line_demo_send"
            },
            {
              "file": "campus/line_notifications.py",
              "line": 34,
              "function": "push_demo_message"
            },
            {
              "file": "campus/line_notifications.py",
              "line": 26,
              "function": "demo_ready"
            }
          ],
          "storage": [
            "data/campus_store.json → line_demo_last_send"
          ]
        },
        {
          "url": "/api/line/settings",
          "methods": [
            "GET",
            "PUT"
          ],
          "file": "campus/line_notifications.py",
          "line": 102,
          "function": "line_settings",
          "tables": [],
          "files": [
            {
              "file": "campus/line_notifications.py",
              "line": 102,
              "function": "line_settings"
            },
            {
              "file": "campus/line_notifications.py",
              "line": 22,
              "function": "channel_ready"
            },
            {
              "file": "campus/line_notifications.py",
              "line": 75,
              "function": "settings_for"
            }
          ],
          "storage": [
            "data/campus_store.json → line_preferences"
          ]
        },
        {
          "url": "/api/conduct/me",
          "methods": [
            "GET"
          ],
          "file": "conduct/__init__.py",
          "line": 344,
          "function": "my_conduct",
          "tables": [
            {
              "name": "conduct_evaluations",
              "file": "conduct/__init__.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1245
                },
                {
                  "file": "init_db.py",
                  "line": 790
                }
              ]
            },
            {
              "name": "conduct_records",
              "file": "conduct/__init__.py",
              "line": 181,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1260
                },
                {
                  "file": "init_db.py",
                  "line": 774
                }
              ]
            },
            {
              "name": "conduct_settings",
              "file": "conduct/__init__.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1278
                },
                {
                  "file": "init_db.py",
                  "line": 804
                }
              ]
            }
          ],
          "files": [
            {
              "file": "conduct/__init__.py",
              "line": 344,
              "function": "my_conduct"
            },
            {
              "file": "conduct/__init__.py",
              "line": 324,
              "function": "_payload"
            },
            {
              "file": "conduct/__init__.py",
              "line": 315,
              "function": "can_manage"
            },
            {
              "file": "conduct/__init__.py",
              "line": 219,
              "function": "build_report"
            },
            {
              "file": "conduct/__init__.py",
              "line": 76,
              "function": "_semester_key"
            },
            {
              "file": "conduct/__init__.py",
              "line": 206,
              "function": "grade_cap"
            },
            {
              "file": "conduct/__init__.py",
              "line": 81,
              "function": "grade_of"
            },
            {
              "file": "conduct/__init__.py",
              "line": 200,
              "function": "merit_offset"
            },
            {
              "file": "app.py",
              "line": 5226,
              "function": "term_of"
            },
            {
              "file": "app.py",
              "line": 1262,
              "function": "current_academic_term"
            },
            {
              "file": "conduct/__init__.py",
              "line": 189,
              "function": "load_evaluations"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "conduct/__init__.py",
              "line": 179,
              "function": "load_records"
            },
            {
              "file": "conduct/__init__.py",
              "line": 87,
              "function": "load_rules"
            },
            {
              "file": "conduct/__init__.py",
              "line": 305,
              "function": "viewer_student_id"
            },
            {
              "file": "conduct/__init__.py",
              "line": 72,
              "function": "_error"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/conduct/students",
          "methods": [
            "GET"
          ],
          "file": "conduct/__init__.py",
          "line": 352,
          "function": "manageable_students",
          "tables": [
            {
              "name": "students",
              "file": "app.py",
              "line": 4450,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 2354
                },
                {
                  "file": "init_db.py",
                  "line": 51
                }
              ]
            }
          ],
          "files": [
            {
              "file": "conduct/__init__.py",
              "line": 352,
              "function": "manageable_students"
            },
            {
              "file": "app.py",
              "line": 4449,
              "function": "list_students"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "conduct/__init__.py",
              "line": 332,
              "function": "_role_guard"
            },
            {
              "file": "conduct/__init__.py",
              "line": 72,
              "function": "_error"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/conduct/students/<student_id>",
          "methods": [
            "GET"
          ],
          "file": "conduct/__init__.py",
          "line": 366,
          "function": "student_conduct",
          "tables": [
            {
              "name": "conduct_evaluations",
              "file": "conduct/__init__.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1245
                },
                {
                  "file": "init_db.py",
                  "line": 790
                }
              ]
            },
            {
              "name": "conduct_records",
              "file": "conduct/__init__.py",
              "line": 181,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1260
                },
                {
                  "file": "init_db.py",
                  "line": 774
                }
              ]
            },
            {
              "name": "conduct_settings",
              "file": "conduct/__init__.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1278
                },
                {
                  "file": "init_db.py",
                  "line": 804
                }
              ]
            }
          ],
          "files": [
            {
              "file": "conduct/__init__.py",
              "line": 366,
              "function": "student_conduct"
            },
            {
              "file": "conduct/__init__.py",
              "line": 324,
              "function": "_payload"
            },
            {
              "file": "conduct/__init__.py",
              "line": 315,
              "function": "can_manage"
            },
            {
              "file": "conduct/__init__.py",
              "line": 219,
              "function": "build_report"
            },
            {
              "file": "conduct/__init__.py",
              "line": 76,
              "function": "_semester_key"
            },
            {
              "file": "conduct/__init__.py",
              "line": 206,
              "function": "grade_cap"
            },
            {
              "file": "conduct/__init__.py",
              "line": 81,
              "function": "grade_of"
            },
            {
              "file": "conduct/__init__.py",
              "line": 200,
              "function": "merit_offset"
            },
            {
              "file": "app.py",
              "line": 5226,
              "function": "term_of"
            },
            {
              "file": "app.py",
              "line": 1262,
              "function": "current_academic_term"
            },
            {
              "file": "conduct/__init__.py",
              "line": 189,
              "function": "load_evaluations"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "conduct/__init__.py",
              "line": 179,
              "function": "load_records"
            },
            {
              "file": "conduct/__init__.py",
              "line": 87,
              "function": "load_rules"
            },
            {
              "file": "conduct/__init__.py",
              "line": 72,
              "function": "_error"
            },
            {
              "file": "conduct/__init__.py",
              "line": 332,
              "function": "_role_guard"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/conduct/records",
          "methods": [
            "POST"
          ],
          "file": "conduct/__init__.py",
          "line": 379,
          "function": "add_record",
          "tables": [
            {
              "name": "conduct_records",
              "file": "conduct/__init__.py",
              "line": 405,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1260
                },
                {
                  "file": "init_db.py",
                  "line": 774
                }
              ]
            },
            {
              "name": "conduct_evaluations",
              "file": "conduct/__init__.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1245
                },
                {
                  "file": "init_db.py",
                  "line": 790
                }
              ]
            },
            {
              "name": "conduct_records",
              "file": "conduct/__init__.py",
              "line": 181,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1260
                },
                {
                  "file": "init_db.py",
                  "line": 774
                }
              ]
            },
            {
              "name": "conduct_settings",
              "file": "conduct/__init__.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1278
                },
                {
                  "file": "init_db.py",
                  "line": 804
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "conduct/__init__.py",
              "line": 379,
              "function": "add_record"
            },
            {
              "file": "conduct/__init__.py",
              "line": 324,
              "function": "_payload"
            },
            {
              "file": "conduct/__init__.py",
              "line": 315,
              "function": "can_manage"
            },
            {
              "file": "conduct/__init__.py",
              "line": 219,
              "function": "build_report"
            },
            {
              "file": "conduct/__init__.py",
              "line": 76,
              "function": "_semester_key"
            },
            {
              "file": "conduct/__init__.py",
              "line": 206,
              "function": "grade_cap"
            },
            {
              "file": "conduct/__init__.py",
              "line": 81,
              "function": "grade_of"
            },
            {
              "file": "conduct/__init__.py",
              "line": 200,
              "function": "merit_offset"
            },
            {
              "file": "app.py",
              "line": 5226,
              "function": "term_of"
            },
            {
              "file": "app.py",
              "line": 1262,
              "function": "current_academic_term"
            },
            {
              "file": "conduct/__init__.py",
              "line": 189,
              "function": "load_evaluations"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "conduct/__init__.py",
              "line": 179,
              "function": "load_records"
            },
            {
              "file": "conduct/__init__.py",
              "line": 87,
              "function": "load_rules"
            },
            {
              "file": "conduct/__init__.py",
              "line": 72,
              "function": "_error"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "conduct/__init__.py",
              "line": 332,
              "function": "_role_guard"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/conduct/records/<int:record_id>",
          "methods": [
            "DELETE"
          ],
          "file": "conduct/__init__.py",
          "line": 418,
          "function": "delete_record",
          "tables": [
            {
              "name": "conduct_records",
              "file": "conduct/__init__.py",
              "line": 422,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1260
                },
                {
                  "file": "init_db.py",
                  "line": 774
                }
              ]
            },
            {
              "name": "conduct_records",
              "file": "conduct/__init__.py",
              "line": 430,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1260
                },
                {
                  "file": "init_db.py",
                  "line": 774
                }
              ]
            },
            {
              "name": "conduct_evaluations",
              "file": "conduct/__init__.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1245
                },
                {
                  "file": "init_db.py",
                  "line": 790
                }
              ]
            },
            {
              "name": "conduct_records",
              "file": "conduct/__init__.py",
              "line": 181,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1260
                },
                {
                  "file": "init_db.py",
                  "line": 774
                }
              ]
            },
            {
              "name": "conduct_settings",
              "file": "conduct/__init__.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1278
                },
                {
                  "file": "init_db.py",
                  "line": 804
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "conduct/__init__.py",
              "line": 418,
              "function": "delete_record"
            },
            {
              "file": "conduct/__init__.py",
              "line": 324,
              "function": "_payload"
            },
            {
              "file": "conduct/__init__.py",
              "line": 315,
              "function": "can_manage"
            },
            {
              "file": "conduct/__init__.py",
              "line": 219,
              "function": "build_report"
            },
            {
              "file": "conduct/__init__.py",
              "line": 76,
              "function": "_semester_key"
            },
            {
              "file": "conduct/__init__.py",
              "line": 206,
              "function": "grade_cap"
            },
            {
              "file": "conduct/__init__.py",
              "line": 81,
              "function": "grade_of"
            },
            {
              "file": "conduct/__init__.py",
              "line": 200,
              "function": "merit_offset"
            },
            {
              "file": "app.py",
              "line": 5226,
              "function": "term_of"
            },
            {
              "file": "app.py",
              "line": 1262,
              "function": "current_academic_term"
            },
            {
              "file": "conduct/__init__.py",
              "line": 189,
              "function": "load_evaluations"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "conduct/__init__.py",
              "line": 179,
              "function": "load_records"
            },
            {
              "file": "conduct/__init__.py",
              "line": 87,
              "function": "load_rules"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "conduct/__init__.py",
              "line": 72,
              "function": "_error"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "conduct/__init__.py",
              "line": 332,
              "function": "_role_guard"
            }
          ],
          "storage": []
        },
        {
          "url": "/api/conduct/evaluations/<student_id>/<semester>",
          "methods": [
            "PUT"
          ],
          "file": "conduct/__init__.py",
          "line": 436,
          "function": "save_evaluation",
          "tables": [
            {
              "name": "conduct_evaluations",
              "file": "conduct/__init__.py",
              "line": 458,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1245
                },
                {
                  "file": "init_db.py",
                  "line": 790
                }
              ]
            },
            {
              "name": "conduct_evaluations",
              "file": "conduct/__init__.py",
              "line": 191,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1245
                },
                {
                  "file": "init_db.py",
                  "line": 790
                }
              ]
            },
            {
              "name": "conduct_records",
              "file": "conduct/__init__.py",
              "line": 181,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1260
                },
                {
                  "file": "init_db.py",
                  "line": 774
                }
              ]
            },
            {
              "name": "conduct_settings",
              "file": "conduct/__init__.py",
              "line": 89,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 1278
                },
                {
                  "file": "init_db.py",
                  "line": 804
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 345,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            },
            {
              "name": "audit_logs",
              "file": "app.py",
              "line": 350,
              "schema": [
                {
                  "file": "smart_ukn.sql",
                  "line": 493
                },
                {
                  "file": "init_db.py",
                  "line": 236
                },
                {
                  "file": "init_db.py",
                  "line": 397
                }
              ]
            }
          ],
          "files": [
            {
              "file": "conduct/__init__.py",
              "line": 436,
              "function": "save_evaluation"
            },
            {
              "file": "conduct/__init__.py",
              "line": 324,
              "function": "_payload"
            },
            {
              "file": "conduct/__init__.py",
              "line": 315,
              "function": "can_manage"
            },
            {
              "file": "conduct/__init__.py",
              "line": 219,
              "function": "build_report"
            },
            {
              "file": "conduct/__init__.py",
              "line": 76,
              "function": "_semester_key"
            },
            {
              "file": "conduct/__init__.py",
              "line": 206,
              "function": "grade_cap"
            },
            {
              "file": "conduct/__init__.py",
              "line": 81,
              "function": "grade_of"
            },
            {
              "file": "conduct/__init__.py",
              "line": 200,
              "function": "merit_offset"
            },
            {
              "file": "app.py",
              "line": 5226,
              "function": "term_of"
            },
            {
              "file": "app.py",
              "line": 1262,
              "function": "current_academic_term"
            },
            {
              "file": "conduct/__init__.py",
              "line": 189,
              "function": "load_evaluations"
            },
            {
              "file": "app.py",
              "line": 1726,
              "function": "fetch_db_rows"
            },
            {
              "file": "app.py",
              "line": 220,
              "function": "get_db_connection"
            },
            {
              "file": "conduct/__init__.py",
              "line": 179,
              "function": "load_records"
            },
            {
              "file": "conduct/__init__.py",
              "line": 87,
              "function": "load_rules"
            },
            {
              "file": "conduct/__init__.py",
              "line": 72,
              "function": "_error"
            },
            {
              "file": "app.py",
              "line": 327,
              "function": "write_audit_log"
            },
            {
              "file": "app.py",
              "line": 320,
              "function": "client_ip"
            },
            {
              "file": "app.py",
              "line": 1742,
              "function": "db_execute"
            },
            {
              "file": "conduct/__init__.py",
              "line": 332,
              "function": "_role_guard"
            }
          ],
          "storage": []
        }
      ],
      "frontend": []
    }
  ],
  "routeCount": 331,
  "schemaCount": 66,
  "schema": {
    "academic_calendar": [
      {
        "file": "smart_ukn.sql",
        "line": 30
      },
      {
        "file": "init_db.py",
        "line": 421
      }
    ],
    "admin_cases": [
      {
        "file": "smart_ukn.sql",
        "line": 59
      }
    ],
    "advisor_messages": [
      {
        "file": "smart_ukn.sql",
        "line": 136
      },
      {
        "file": "init_db.py",
        "line": 936
      }
    ],
    "anniversary_events": [
      {
        "file": "smart_ukn.sql",
        "line": 165
      },
      {
        "file": "init_db.py",
        "line": 821
      }
    ],
    "anniversary_wishes": [
      {
        "file": "smart_ukn.sql",
        "line": 190
      },
      {
        "file": "init_db.py",
        "line": 837
      }
    ],
    "announcements": [
      {
        "file": "smart_ukn.sql",
        "line": 205
      },
      {
        "file": "init_db.py",
        "line": 522
      }
    ],
    "announcement_reads": [
      {
        "file": "smart_ukn.sql",
        "line": 234
      },
      {
        "file": "init_db.py",
        "line": 535
      }
    ],
    "assignments": [
      {
        "file": "smart_ukn.sql",
        "line": 258
      },
      {
        "file": "init_db.py",
        "line": 546
      }
    ],
    "assignment_submissions": [
      {
        "file": "smart_ukn.sql",
        "line": 287
      },
      {
        "file": "init_db.py",
        "line": 561
      }
    ],
    "attendance_records": [
      {
        "file": "smart_ukn.sql",
        "line": 310
      },
      {
        "file": "init_db.py",
        "line": 469
      }
    ],
    "audit_logs": [
      {
        "file": "smart_ukn.sql",
        "line": 493
      },
      {
        "file": "init_db.py",
        "line": 236
      },
      {
        "file": "init_db.py",
        "line": 397
      }
    ],
    "certificates": [
      {
        "file": "smart_ukn.sql",
        "line": 675
      },
      {
        "file": "init_db.py",
        "line": 121
      }
    ],
    "checklist_items": [
      {
        "file": "smart_ukn.sql",
        "line": 929
      },
      {
        "file": "init_db.py",
        "line": 213
      }
    ],
    "checklist_progress": [
      {
        "file": "smart_ukn.sql",
        "line": 964
      },
      {
        "file": "init_db.py",
        "line": 455
      }
    ],
    "class_groups": [
      {
        "file": "smart_ukn.sql",
        "line": 987
      },
      {
        "file": "init_db.py",
        "line": 884
      }
    ],
    "class_group_members": [
      {
        "file": "smart_ukn.sql",
        "line": 1015
      },
      {
        "file": "init_db.py",
        "line": 894
      }
    ],
    "class_notices": [
      {
        "file": "smart_ukn.sql",
        "line": 1040
      },
      {
        "file": "init_db.py",
        "line": 905
      }
    ],
    "class_notice_recipients": [
      {
        "file": "smart_ukn.sql",
        "line": 1100
      },
      {
        "file": "init_db.py",
        "line": 925
      }
    ],
    "class_schedule": [
      {
        "file": "smart_ukn.sql",
        "line": 1188
      },
      {
        "file": "init_db.py",
        "line": 489
      }
    ],
    "conduct_evaluations": [
      {
        "file": "smart_ukn.sql",
        "line": 1245
      },
      {
        "file": "init_db.py",
        "line": 790
      }
    ],
    "conduct_records": [
      {
        "file": "smart_ukn.sql",
        "line": 1260
      },
      {
        "file": "init_db.py",
        "line": 774
      }
    ],
    "conduct_settings": [
      {
        "file": "smart_ukn.sql",
        "line": 1278
      },
      {
        "file": "init_db.py",
        "line": 804
      }
    ],
    "counseling_records": [
      {
        "file": "smart_ukn.sql",
        "line": 1291
      },
      {
        "file": "init_db.py",
        "line": 997
      }
    ],
    "course_changes": [
      {
        "file": "smart_ukn.sql",
        "line": 1327
      },
      {
        "file": "init_db.py",
        "line": 973
      }
    ],
    "course_map": [
      {
        "file": "smart_ukn.sql",
        "line": 1358
      },
      {
        "file": "init_db.py",
        "line": 84
      }
    ],
    "deadlines": [
      {
        "file": "smart_ukn.sql",
        "line": 1499
      },
      {
        "file": "init_db.py",
        "line": 377
      }
    ],
    "departments": [
      {
        "file": "smart_ukn.sql",
        "line": 1530
      },
      {
        "file": "init_db.py",
        "line": 41
      }
    ],
    "dorm_applications": [
      {
        "file": "smart_ukn.sql",
        "line": 1556
      }
    ],
    "events": [
      {
        "file": "smart_ukn.sql",
        "line": 1594
      }
    ],
    "event_registrations": [
      {
        "file": "smart_ukn.sql",
        "line": 1625
      }
    ],
    "faculty_profiles": [
      {
        "file": "smart_ukn.sql",
        "line": 1666
      },
      {
        "file": "init_db.py",
        "line": 698
      }
    ],
    "graduation_requirements": [
      {
        "file": "smart_ukn.sql",
        "line": 1738
      },
      {
        "file": "init_db.py",
        "line": 317
      }
    ],
    "knowledge_base": [
      {
        "file": "smart_ukn.sql",
        "line": 1765
      },
      {
        "file": "init_db.py",
        "line": 181
      }
    ],
    "knowledge_categories": [
      {
        "file": "smart_ukn.sql",
        "line": 1795
      },
      {
        "file": "init_db.py",
        "line": 152
      }
    ],
    "leave_requests": [
      {
        "file": "smart_ukn.sql",
        "line": 1821
      },
      {
        "file": "init_db.py",
        "line": 572
      }
    ],
    "lockers": [
      {
        "file": "smart_ukn.sql",
        "line": 1854
      }
    ],
    "meetings": [
      {
        "file": "smart_ukn.sql",
        "line": 1941
      }
    ],
    "meeting_members": [
      {
        "file": "smart_ukn.sql",
        "line": 1974
      }
    ],
    "moodle_links": [
      {
        "file": "smart_ukn.sql",
        "line": 2009
      }
    ],
    "notification_log": [
      {
        "file": "smart_ukn.sql",
        "line": 2030
      },
      {
        "file": "init_db.py",
        "line": 854
      }
    ],
    "online_systems": [
      {
        "file": "smart_ukn.sql",
        "line": 2064
      },
      {
        "file": "init_db.py",
        "line": 163
      }
    ],
    "online_applications": [
      {
        "file": "smart_ukn.sql",
        "line": 2085
      },
      {
        "file": "init_db.py",
        "line": 735
      }
    ],
    "user_seals": [
      {
        "file": "smart_ukn.sql",
        "line": 2106
      },
      {
        "file": "init_db.py",
        "line": 757
      }
    ],
    "report_download_logs": [
      {
        "file": "smart_ukn.sql",
        "line": 2126
      }
    ],
    "report_favorites": [
      {
        "file": "smart_ukn.sql",
        "line": 2149
      }
    ],
    "report_files": [
      {
        "file": "smart_ukn.sql",
        "line": 2171
      }
    ],
    "report_view_logs": [
      {
        "file": "smart_ukn.sql",
        "line": 2199
      }
    ],
    "room_bookings": [
      {
        "file": "smart_ukn.sql",
        "line": 2212
      }
    ],
    "scholarships": [
      {
        "file": "smart_ukn.sql",
        "line": 2243
      },
      {
        "file": "init_db.py",
        "line": 639
      }
    ],
    "search_feedback": [
      {
        "file": "smart_ukn.sql",
        "line": 2283
      },
      {
        "file": "init_db.py",
        "line": 288
      }
    ],
    "search_logs": [
      {
        "file": "smart_ukn.sql",
        "line": 2308
      },
      {
        "file": "init_db.py",
        "line": 442
      }
    ],
    "self_reviews": [
      {
        "file": "smart_ukn.sql",
        "line": 2337
      },
      {
        "file": "init_db.py",
        "line": 717
      }
    ],
    "students": [
      {
        "file": "smart_ukn.sql",
        "line": 2354
      },
      {
        "file": "init_db.py",
        "line": 51
      }
    ],
    "student_credits": [
      {
        "file": "smart_ukn.sql",
        "line": 2454
      },
      {
        "file": "init_db.py",
        "line": 104
      }
    ],
    "student_privacy_settings": [
      {
        "file": "smart_ukn.sql",
        "line": 3397
      },
      {
        "file": "init_db.py",
        "line": 303
      }
    ],
    "student_records": [
      {
        "file": "smart_ukn.sql",
        "line": 3420
      },
      {
        "file": "init_db.py",
        "line": 1030
      }
    ],
    "synonym_dictionary": [
      {
        "file": "smart_ukn.sql",
        "line": 3605
      },
      {
        "file": "init_db.py",
        "line": 200
      }
    ],
    "teacher_directory": [
      {
        "file": "smart_ukn.sql",
        "line": 3638
      }
    ],
    "unmatched_queries": [
      {
        "file": "smart_ukn.sql",
        "line": 3721
      },
      {
        "file": "init_db.py",
        "line": 273
      }
    ],
    "users": [
      {
        "file": "smart_ukn.sql",
        "line": 3752
      },
      {
        "file": "init_db.py",
        "line": 66
      }
    ],
    "user_preferences": [
      {
        "file": "smart_ukn.sql",
        "line": 3878
      },
      {
        "file": "init_db.py",
        "line": 683
      }
    ],
    "visitor_logs": [
      {
        "file": "smart_ukn.sql",
        "line": 3911
      },
      {
        "file": "init_db.py",
        "line": 335
      }
    ],
    "visit_bookings": [
      {
        "file": "smart_ukn.sql",
        "line": 3939
      }
    ],
    "application_progress": [
      {
        "file": "init_db.py",
        "line": 254
      }
    ],
    "password_reset_requests": [
      {
        "file": "init_db.py",
        "line": 360
      }
    ],
    "scholarship_applications": [
      {
        "file": "init_db.py",
        "line": 662
      }
    ]
  }
};
