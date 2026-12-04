@echo off
chcp 65001 >nul
title AI链习室 - 数据库查看
echo ============================================================
echo    AI 链习室  数据库表清单与真实数据量
echo ============================================================
echo.
echo   连接: 127.0.0.1:3307 / ai_lianxishi
echo.
"C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe" -h 127.0.0.1 -P 3307 -u root ai_lianxishi -e "SELECT '=== 8 tables ===' AS info; SHOW TABLES; SELECT '=== row counts ===' AS info; SELECT 'admin_user' AS tbl, COUNT(*) AS total_rows FROM admin_user UNION ALL SELECT 'banner', COUNT(*) FROM banner UNION ALL SELECT 'question_category', COUNT(*) FROM question_category UNION ALL SELECT 'question', COUNT(*) FROM question UNION ALL SELECT 'paper', COUNT(*) FROM paper UNION ALL SELECT 'paper_question', COUNT(*) FROM paper_question UNION ALL SELECT 'exam_record', COUNT(*) FROM exam_record UNION ALL SELECT 'exam_answer', COUNT(*) FROM exam_answer; SELECT '=== valid (not deleted) ===' AS info; SELECT 'question' AS tbl, COUNT(*) AS valid_rows FROM question WHERE is_deleted=0 UNION ALL SELECT 'paper', COUNT(*) FROM paper WHERE is_deleted=0;"
echo.
echo ============================================================
echo   说明：question 表 417 行中有效 15 条，其余为逻辑删除(is_deleted=1)
echo         paper 表 45 行中有效 22 条，接口只返回未删除数据
echo ============================================================
echo.
pause
