import difflib

def generate_diff_html(code1, code2):
    code1_lines = code1.splitlines()
    code2_lines = code2.splitlines()

    diff = difflib.HtmlDiff(tabsize=4, wrapcolumn=80)

    return diff.make_table(
        code1_lines,
        code2_lines,
        fromdesc="File 1",
        todesc="File 2",
        context=False,
        numlines=2
    )
