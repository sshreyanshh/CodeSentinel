from app.pipeline import analyze_source


def test_screenshot_style_console_output_is_valid():
    report = analyze_source("int main() { int x = 0; cout << x; return 0; }")
    assert report["success"]
    assert report["syntax_valid"] is True
    assert report["syntax"]["errors"] == []


def test_common_headers_namespace_and_stream_io():
    source = '''#include <iostream>
using namespace std;
int main() {
  int age;
  cin >> age;
  cout << "Age: " << age << endl;
  return 0;
}'''
    report = analyze_source(source)
    assert report["success"]


def test_std_qualified_io_types_and_shift_expression():
    source = '''#include <iostream>
#include <string>
int main(void) {
  std::string word = "hello";
  int bits = 2 << 1;
  std::cout << word << std::endl;
  std::cin >> bits;
  return 0;
}'''
    report = analyze_source(source)
    assert report["success"]


def test_empty_statement_is_valid_cpp():
    report = analyze_source("int main() { if (true); while (false); return 0; }")
    assert report["success"]


def test_types_compound_assignments_operations_and_loops():
    source = '''int main() {
  double total = 0.0;
  int i = 0;
  for (i = 0; i < 4; i++) { total += i * 2; }
  while (i > 0 && total >= 0) { i--; }
  do { i++; } while (i < 2);
  return 0;
}'''
    report = analyze_source(source)
    assert report["success"]


def test_conditionals_logical_operators_and_boolean_variables():
    report = analyze_source("int main() { bool okay = true; if (!okay || 2 >= 1) { cout << 'Y'; } else cout << 'N'; return 0; }")
    assert report["success"]


def test_reports_unterminated_string_as_lexical_error():
    report = analyze_source('int main() { cout << "unfinished; }')
    assert report["lexical"]["errors"]
    assert report["syntax"]["status"] == "skipped"
