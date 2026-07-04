"""
知识库多格式文件解析单元测试
测试：ALLOWED_EXTENSIONS 扩展、_extract_text_from_file 各格式解析、文件列表过滤逻辑
"""
import pytest
import sys
import os

# 确保项目根目录在路径中
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


# ============================================================
# 测试1：ALLOWED_EXTENSIONS 扩展验证
# ============================================================

class TestAllowedExtensions:
    """测试知识库支持的文件扩展名集合"""

    @pytest.fixture(autouse=True)
    def setup(self):
        from backend.api.knowledge import ALLOWED_EXTENSIONS
        self.allowed = ALLOWED_EXTENSIONS

    def test_contains_original_formats(self):
        """应包含原有的5种格式"""
        for ext in ['.txt', '.pdf', '.docx', '.pptx', '.md']:
            assert ext in self.allowed

    def test_contains_new_doc_formats(self):
        """应包含新增的Word/PPT旧版格式"""
        for ext in ['.doc', '.ppt', '.rtf', '.odt']:
            assert ext in self.allowed

    def test_contains_new_table_formats(self):
        """应包含新增的表格格式"""
        for ext in ['.xlsx', '.csv']:
            assert ext in self.allowed

    def test_contains_new_web_formats(self):
        """应包含新增的网页格式（含 .htm）"""
        assert '.html' in self.allowed
        assert '.htm' in self.allowed

    def test_contains_epub_format(self):
        """应包含 epub 电子书格式"""
        assert '.epub' in self.allowed

    def test_total_extension_count(self):
        """扩展名总数应为14种"""
        assert len(self.allowed) == 14

    def test_all_extensions_lowercase(self):
        """所有扩展名应为小写"""
        for ext in self.allowed:
            assert ext == ext.lower()
            assert ext.startswith('.')


# ============================================================
# 测试2：_extract_text_from_file 文本/Markdown 解析
# ============================================================

class TestExtractTextFromTxt:
    """测试 txt/md 文件解析（无外部依赖）"""

    @pytest.fixture(autouse=True)
    def setup(self):
        from backend.api.knowledge import _extract_text_from_file
        self.extract = _extract_text_from_file

    def test_extract_txt(self, tmp_path):
        """应正确读取 txt 文件内容"""
        p = tmp_path / "sample.txt"
        p.write_text("Hello 知识库", encoding='utf-8')
        text = self.extract(str(p), "sample.txt")
        assert "Hello" in text
        assert "知识库" in text

    def test_extract_md(self, tmp_path):
        """应正确读取 md 文件内容"""
        p = tmp_path / "note.md"
        p.write_text("# 标题\n正文内容", encoding='utf-8')
        text = self.extract(str(p), "note.md")
        assert "标题" in text
        assert "正文内容" in text

    def test_extract_txt_uppercase_ext(self, tmp_path):
        """大写扩展名应被正确识别（小写化处理）"""
        p = tmp_path / "UPPER.TXT"
        p.write_text("大写扩展名内容", encoding='utf-8')
        text = self.extract(str(p), "UPPER.TXT")
        assert "大写扩展名内容" in text


# ============================================================
# 测试3：_extract_text_from_file CSV 解析
# ============================================================

class TestExtractTextFromCsv:
    """测试 csv 文件解析（仅依赖标准库 csv 模块）"""

    @pytest.fixture(autouse=True)
    def setup(self):
        from backend.api.knowledge import _extract_text_from_file
        self.extract = _extract_text_from_file

    def test_extract_csv(self, tmp_path):
        """应将 csv 每行单元格用 | 分隔"""
        p = tmp_path / "data.csv"
        p.write_text("姓名,年龄\n张三,20\n李四,22", encoding='utf-8')
        text = self.extract(str(p), "data.csv")
        assert "姓名 | 年龄" in text
        assert "张三 | 20" in text
        assert "李四 | 22" in text

    def test_extract_empty_csv(self, tmp_path):
        """空 csv 不应崩溃"""
        p = tmp_path / "empty.csv"
        p.write_text("", encoding='utf-8')
        text = self.extract(str(p), "empty.csv")
        assert text == ""


# ============================================================
# 测试4：_extract_text_from_file HTML 解析
# ============================================================

class TestExtractTextFromHtml:
    """测试 html/htm 文件解析（无 bs4 时走正则回退）"""

    @pytest.fixture(autouse=True)
    def setup(self):
        from backend.api.knowledge import _extract_text_from_file
        self.extract = _extract_text_from_file

    def test_extract_html_strips_tags(self, tmp_path):
        """应去除 HTML 标签并提取文本"""
        p = tmp_path / "page.html"
        p.write_text("<html><body><h1>标题</h1><p>段落内容</p></body></html>", encoding='utf-8')
        text = self.extract(str(p), "page.html")
        assert "标题" in text
        assert "段落内容" in text
        assert "<h1>" not in text

    def test_extract_htm_extension(self, tmp_path):
        """应支持 .htm 扩展名"""
        p = tmp_path / "page.htm"
        p.write_text("<html><body><p>HTM内容</p></body></html>", encoding='utf-8')
        text = self.extract(str(p), "page.htm")
        assert "HTM内容" in text

    def test_extract_html_removes_script_style(self, tmp_path):
        """应移除 script 和 style 标签内容"""
        p = tmp_path / "with_script.html"
        content = "<html><head><style>body{color:red}</style></head><body><script>alert(1)</script><p>可见文本</p></body></html>"
        p.write_text(content, encoding='utf-8')
        text = self.extract(str(p), "with_script.html")
        assert "可见文本" in text
        assert "alert" not in text
        assert "color:red" not in text


# ============================================================
# 测试5：_extract_text_from_file RTF 回退解析
# ============================================================

class TestExtractTextFromRtf:
    """测试 rtf 文件回退解析（无 textract 时用正则清理 RTF 标记）"""

    @pytest.fixture(autouse=True)
    def setup(self):
        from backend.api.knowledge import _extract_text_from_file
        self.extract = _extract_text_from_file

    def test_extract_rtf_fallback(self, tmp_path):
        """无 textract 时应使用正则清理 RTF 控制字"""
        try:
            import textract  # noqa: F401
            pytest.skip("textract 已安装，跳过回退解析测试")
        except ImportError:
            pass
        p = tmp_path / "doc.rtf"
        # 模拟 RTF 内容：控制字 + 可读文本
        rtf_content = "{\\rtf1\\ansi Hello World\\par}"
        p.write_text(rtf_content, encoding='utf-8')
        text = self.extract(str(p), "doc.rtf")
        # 应保留可读文本
        assert "Hello World" in text
        # 应清理掉 RTF 控制字
        assert "\\rtf1" not in text
        assert "\\par" not in text


# ============================================================
# 测试6：缺少依赖库时的异常提示
# ============================================================

class TestMissingDependencyExceptions:
    """测试缺少第三方库时应抛出含安装提示的异常"""

    @pytest.fixture(autouse=True)
    def setup(self):
        from backend.api.knowledge import _extract_text_from_file
        self.extract = _extract_text_from_file

    def test_ppt_requires_textract(self, tmp_path):
        """无 textract 时 .ppt 应提示安装 textract"""
        try:
            import textract  # noqa: F401
            pytest.skip("textract 已安装，跳过缺失依赖测试")
        except ImportError:
            pass
        p = tmp_path / "old.ppt"
        p.write_bytes(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1")  # OLE 头
        with pytest.raises(Exception) as exc_info:
            self.extract(str(p), "old.ppt")
        assert "textract" in str(exc_info.value)

    def test_epub_requires_libs(self, tmp_path):
        """无 ebooklib/bs4 时 .epub 应提示安装"""
        try:
            import ebooklib  # noqa: F401
            from bs4 import BeautifulSoup  # noqa: F401
            pytest.skip("ebooklib/bs4 已安装，跳过缺失依赖测试")
        except ImportError:
            pass
        p = tmp_path / "book.epub"
        p.write_bytes(b"PK\x03\x04")  # zip 头
        with pytest.raises(Exception) as exc_info:
            self.extract(str(p), "book.epub")
        msg = str(exc_info.value)
        assert "ebooklib" in msg or "beautifulsoup4" in msg

    def test_xlsx_requires_openpyxl(self, tmp_path):
        """无 openpyxl 时 .xlsx 应提示安装"""
        try:
            import openpyxl  # noqa: F401
            pytest.skip("openpyxl 已安装，跳过缺失依赖测试")
        except ImportError:
            pass
        p = tmp_path / "sheet.xlsx"
        p.write_bytes(b"PK\x03\x04")  # zip 头
        with pytest.raises(Exception) as exc_info:
            self.extract(str(p), "sheet.xlsx")
        assert "openpyxl" in str(exc_info.value)


# ============================================================
# 测试7：文件列表过滤逻辑（基于 ALLOWED_EXTENSIONS）
# ============================================================

class TestFileListFiltering:
    """测试文件列表过滤使用 ALLOWED_EXTENSIONS 而非硬编码 endswith 链"""

    @pytest.fixture(autouse=True)
    def setup(self):
        from backend.api.knowledge import ALLOWED_EXTENSIONS
        self.allowed = ALLOWED_EXTENSIONS

    def test_filter_includes_new_formats(self):
        """过滤表达式应包含新增格式文件"""
        sample_files = [
            "doc.txt", "data.csv", "page.html", "page.htm",
            "sheet.xlsx", "book.epub", "old.doc", "slides.ppt",
            "rich.rtf", "writer.odt", "note.md", "doc.pdf",
            "word.docx", "slides.pptx", "ignore.png", "readme"
        ]
        # 复用端点中的过滤表达式
        filtered = [f for f in sample_files if os.path.splitext(f)[1].lower() in self.allowed]
        # 新增格式应被包含
        assert "data.csv" in filtered
        assert "page.html" in filtered
        assert "page.htm" in filtered
        assert "sheet.xlsx" in filtered
        assert "book.epub" in filtered
        assert "old.doc" in filtered
        assert "slides.ppt" in filtered
        assert "rich.rtf" in filtered
        assert "writer.odt" in filtered
        # 非白名单应被排除
        assert "ignore.png" not in filtered
        assert "readme" not in filtered

    def test_filter_case_insensitive(self):
        """过滤应对扩展名大小写不敏感"""
        sample_files = ["A.CSV", "B.HTML", "c.htm", "D.XLSX"]
        filtered = [f for f in sample_files if os.path.splitext(f)[1].lower() in self.allowed]
        assert sorted(filtered) == sorted(sample_files)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
