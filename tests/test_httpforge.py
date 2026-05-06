#!/usr/bin/env python3
"""
HTTPForge Test Suite
HTTPForge测试套件
"""

import json
import sys
import unittest
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from httpforge import (
    SimpleYAML,
    TemplateEngine,
    JSONPath,
    HTTPClient,
    Colors,
    colorize,
)


class TestSimpleYAML(unittest.TestCase):
    """Test SimpleYAML parser."""
    
    def test_parse_simple_dict(self):
        """Test parsing simple dictionary."""
        yaml_content = """
key1: value1
key2: value2
"""
        result = SimpleYAML.load(yaml_content)
        self.assertEqual(result['key1'], 'value1')
        self.assertEqual(result['key2'], 'value2')
    
    def test_parse_nested_dict(self):
        """Test parsing nested dictionary."""
        yaml_content = """
parent:
  child1: value1
  child2: value2
"""
        result = SimpleYAML.load(yaml_content)
        self.assertEqual(result['parent']['child1'], 'value1')
        self.assertEqual(result['parent']['child2'], 'value2')
    
    def test_parse_list(self):
        """Test parsing list."""
        yaml_content = """
items:
  - item1
  - item2
  - item3
"""
        result = SimpleYAML.load(yaml_content)
        self.assertEqual(len(result['items']), 3)
        self.assertEqual(result['items'][0], 'item1')
    
    def test_parse_types(self):
        """Test parsing different types."""
        yaml_content = """
string: hello
integer: 42
float: 3.14
boolean_true: true
boolean_false: false
null_value: null
"""
        result = SimpleYAML.load(yaml_content)
        self.assertEqual(result['string'], 'hello')
        self.assertEqual(result['integer'], 42)
        self.assertEqual(result['float'], 3.14)
        self.assertEqual(result['boolean_true'], True)
        self.assertEqual(result['boolean_false'], False)
        self.assertIsNone(result['null_value'])


class TestTemplateEngine(unittest.TestCase):
    """Test TemplateEngine."""
    
    def test_simple_substitution(self):
        """Test simple variable substitution."""
        template = "Hello, {{name}}!"
        context = {'name': 'World'}
        result = TemplateEngine.render(template, context)
        self.assertEqual(result, "Hello, World!")
    
    def test_nested_substitution(self):
        """Test nested variable substitution."""
        template = "{{user.name}} is {{user.age}} years old"
        context = {'user': {'name': 'Alice', 'age': 30}}
        result = TemplateEngine.render(template, context)
        self.assertEqual(result, "Alice is 30 years old")
    
    def test_missing_variable(self):
        """Test missing variable handling."""
        template = "Hello, {{missing}}!"
        context = {}
        result = TemplateEngine.render(template, context)
        self.assertEqual(result, "Hello, {{missing}}!")
    
    def test_render_dict(self):
        """Test rendering dictionary."""
        data = {
            'name': '{{user}}',
            'nested': {
                'value': '{{val}}'
            }
        }
        context = {'user': 'John', 'val': 42}
        result = TemplateEngine.render_dict(data, context)
        self.assertEqual(result['name'], 'John')
        self.assertEqual(result['nested']['value'], '42')


class TestJSONPath(unittest.TestCase):
    """Test JSONPath extractor."""
    
    def test_simple_path(self):
        """Test simple path extraction."""
        data = {'name': 'John', 'age': 30}
        result = JSONPath.extract(data, '$.name')
        self.assertEqual(result, 'John')
    
    def test_nested_path(self):
        """Test nested path extraction."""
        data = {'user': {'profile': {'name': 'Alice'}}}
        result = JSONPath.extract(data, '$.user.profile.name')
        self.assertEqual(result, 'Alice')
    
    def test_array_index(self):
        """Test array index extraction."""
        data = {'users': [{'name': 'Alice'}, {'name': 'Bob'}]}
        result = JSONPath.extract(data, '$.users[1].name')
        self.assertEqual(result, 'Bob')
    
    def test_missing_path(self):
        """Test missing path handling."""
        data = {'name': 'John'}
        result = JSONPath.extract(data, '$.missing')
        self.assertIsNone(result)


class TestHTTPClient(unittest.TestCase):
    """Test HTTPClient."""
    
    def test_initialization(self):
        """Test client initialization."""
        client = HTTPClient(timeout=60, verify_ssl=False)
        self.assertEqual(client.timeout, 60)
        self.assertFalse(client.verify_ssl)
    
    def test_get_request(self):
        """Test GET request to httpbin."""
        client = HTTPClient()
        response = client.request('GET', 'https://httpbin.org/get')
        
        self.assertEqual(response['status'], 200)
        self.assertIn('body', response)
        self.assertIn('elapsed_ms', response)
    
    def test_post_request(self):
        """Test POST request to httpbin."""
        client = HTTPClient()
        body = json.dumps({'test': 'data'})
        response = client.request(
            'POST',
            'https://httpbin.org/post',
            headers={'Content-Type': 'application/json'},
            body=body
        )
        
        self.assertEqual(response['status'], 200)
        self.assertIn('body', response)


class TestColors(unittest.TestCase):
    """Test color utilities."""
    
    def test_colorize(self):
        """Test colorize function."""
        text = "Hello"
        colored = colorize(text, Colors.RED)
        self.assertIn(Colors.RED, colored)
        self.assertIn(Colors.RESET, colored)
        self.assertIn(text, colored)


class TestIntegration(unittest.TestCase):
    """Integration tests."""
    
    def test_full_workflow(self):
        """Test full workflow with YAML config."""
        yaml_content = """
global:
  base_url: https://httpbin.org
  headers:
    Content-Type: application/json

requests:
  test-get:
    method: GET
    url: /get
  
  test-post:
    method: POST
    url: /post
    body:
      name: test
"""
        config = SimpleYAML.load(yaml_content)
        
        # Verify config loaded correctly
        self.assertEqual(config['global']['base_url'], 'https://httpbin.org')
        self.assertIn('test-get', config['requests'])
        self.assertIn('test-post', config['requests'])


def run_tests():
    """Run all tests."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestSimpleYAML))
    suite.addTests(loader.loadTestsFromTestCase(TestTemplateEngine))
    suite.addTests(loader.loadTestsFromTestCase(TestJSONPath))
    suite.addTests(loader.loadTestsFromTestCase(TestHTTPClient))
    suite.addTests(loader.loadTestsFromTestCase(TestColors))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
