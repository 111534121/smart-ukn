"""12/27：course_map 裡 course_id 以 HRS_ 開頭的列只提供缺曠扣考用的全學期時數，
不能出現在課程地圖／修課檢核。"""
import app as app_module


def test_course_map_sql_excludes_hours_only_rows():
    sql = app_module.COURSE_MAP_SQL
    assert "NOT LIKE 'HRS" in sql
    assert sql.index("NOT LIKE 'HRS") < sql.index("ORDER BY")


def test_no_demo_wording_in_course_map_sql():
    assert "DEMO" not in app_module.COURSE_MAP_SQL
