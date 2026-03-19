"""测试工具模块"""

import pytest

from app.utils.yaml_parser import YamlParser


class TestYamlParser:
    """YamlParser 单元测试"""

    def test_parse_valid_frontmatter(self):
        """测试解析有效的 frontmatter"""
        content = """---
name: test-skill
description: 测试 skill 描述
version: 1.0.0
author: test-author
tags: [tag1, tag2]
---

# Skill Content
"""
        result = YamlParser.parse_skill_md(content)

        assert result is not None
        assert result.name == "test-skill"
        assert result.description == "测试 skill 描述"
        assert result.version == "1.0.0"
        assert result.author == "test-author"
        assert result.tags == ["tag1", "tag2"]

    def test_parse_minimal_frontmatter(self):
        """测试解析最小 frontmatter"""
        content = """---
name: minimal-skill
description: 最小描述
---

# Content
"""
        result = YamlParser.parse_skill_md(content)

        assert result is not None
        assert result.name == "minimal-skill"
        assert result.version == "1.0.0"  # 默认版本

    def test_parse_multiline_description(self):
        """测试解析多行描述"""
        content = """---
name: multi-skill
description: |
  第一行描述
  第二行描述
  第三行描述
---

# Content
"""
        result = YamlParser.parse_skill_md(content)

        assert result is not None
        assert "第一行描述" in result.description
        assert "第二行描述" in result.description

    def test_parse_no_frontmatter(self):
        """测试无 frontmatter 的情况"""
        content = "# Just markdown content\n\nNo frontmatter here."
        result = YamlParser.parse_skill_md(content)

        assert result is None

    def test_parse_invalid_yaml(self):
        """测试无效 YAML 格式"""
        content = """---
invalid: yaml: content: [unclosed
---

# Content
"""
        result = YamlParser.parse_skill_md(content)

        assert result is None