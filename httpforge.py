#!/usr/bin/env python3
"""
HTTPForge - Lightweight Configuration-Driven HTTP API Testing CLI
轻量级配置驱动型HTTP API测试CLI工具

A powerful, zero-dependency CLI tool for API testing and automation.
纯Python实现，零第三方依赖。
"""

import argparse
import json
import re
import ssl
import sys
import urllib.request
import urllib.parse
import urllib.error
from collections.abc import Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any, Optional


__version__ = "1.0.0"
__author__ = "HTTPForge Team"


# ANSI Color Codes
class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"


def colorize(text: str, color: str) -> str:
    """Apply color to text."""
    return f"{color}{text}{Colors.RESET}"


def print_logo():
    """Print HTTPForge ASCII logo."""
    logo = f"""
{Colors.CYAN}╔═══════════════════════════════════════════════════════════╗
║{Colors.BOLD}  ██╗  ██╗████████╗████████╗██████╗ ███████╗ ██████╗ ███████╗{Colors.RESET}{Colors.CYAN}  ║
║{Colors.BOLD}  ██║  ██║╚══██╔══╝╚══██╔══╝██╔══██╗██╔════╝██╔═══██╗██╔════╝{Colors.RESET}{Colors.CYAN}  ║
║{Colors.BOLD}  ███████║   ██║      ██║   ██████╔╝█████╗  ██║   ██║███████╗{Colors.RESET}{Colors.CYAN}  ║
║{Colors.BOLD}  ██╔══██║   ██║      ██║   ██╔═══╝ ██╔══╝  ██║   ██║╚════██║{Colors.RESET}{Colors.CYAN}  ║
║{Colors.BOLD}  ██║  ██║   ██║      ██║   ██║     ██║     ╚██████╔╝███████║{Colors.RESET}{Colors.CYAN}  ║
║{Colors.BOLD}  ╚═╝  ╚═╝   ╚═╝      ╚═╝   ╚═╝     ╚═╝      ╚═════╝ ╚══════╝{Colors.RESET}{Colors.CYAN}  ║
║                                                           ║
║  {Colors.YELLOW}Lightweight Configuration-Driven HTTP API Testing CLI{Colors.CYAN}     ║
║  {Colors.DIM}Version {__version__} | Zero Dependencies | Python 3.8+{Colors.CYAN}        ║
╚═══════════════════════════════════════════════════════════╝{Colors.RESET}
"""
    print(logo)


class SimpleYAML:
    """Minimal YAML parser for configuration files (zero dependencies)."""
    
    @staticmethod
    def load(content: str) -> dict:
        """Parse simple YAML content into Python dict."""
        result = {}
        current_key = None
        current_list = None
        indent_stack = [(0, result)]
        
        lines = content.split('\n')
        i = 0
        while i < len(lines):
            line = lines[i]
            stripped = line.lstrip()
            
            # Skip empty lines and comments
            if not stripped or stripped.startswith('#'):
                i += 1
                continue
            
            indent = len(line) - len(stripped)
            
            # Handle list items
            if stripped.startswith('- '):
                value = stripped[2:].strip()
                
                # Find appropriate parent
                while indent_stack and indent_stack[-1][0] >= indent:
                    indent_stack.pop()
                
                parent = indent_stack[-1][1] if indent_stack else result
                
                if isinstance(parent, dict):
                    # Need to find the list
                    if current_key and isinstance(parent.get(current_key), list):
                        target_list = parent[current_key]
                    else:
                        continue
                elif isinstance(parent, list):
                    target_list = parent
                else:
                    continue
                
                # Check if value contains key-value pair
                if ':' in value and not value.startswith('"') and not value.startswith("'"):
                    key, val = value.split(':', 1)
                    key = key.strip()
                    val = val.strip()
                    parsed_val = SimpleYAML._parse_value(val)
                    target_list.append({key: parsed_val})
                    indent_stack.append((indent + 2, target_list[-1]))
                else:
                    target_list.append(SimpleYAML._parse_value(value))
                
                i += 1
                continue
            
            # Handle key-value pairs
            if ':' in stripped:
                key, value = stripped.split(':', 1)
                key = key.strip()
                value = value.strip()
                
                # Pop stack to appropriate level
                while indent_stack and indent_stack[-1][0] >= indent:
                    indent_stack.pop()
                
                parent = indent_stack[-1][1] if indent_stack else result
                
                if not value:
                    # Could be a nested dict or list
                    # Peek next line
                    if i + 1 < len(lines):
                        next_line = lines[i + 1].lstrip()
                        if next_line.startswith('- '):
                            parent[key] = []
                            current_key = key
                        else:
                            parent[key] = {}
                            indent_stack.append((indent, parent[key]))
                    else:
                        parent[key] = {}
                else:
                    parent[key] = SimpleYAML._parse_value(value)
                
                current_key = key
            
            i += 1
        
        return result
    
    @staticmethod
    def _parse_value(value: str) -> Any:
        """Parse a YAML value to appropriate Python type."""
        value = value.strip()
        
        # Remove quotes
        if (value.startswith('"') and value.endswith('"')) or \
           (value.startswith("'") and value.endswith("'")):
            return value[1:-1]
        
        # Boolean
        if value.lower() in ('true', 'yes', 'on'):
            return True
        if value.lower() in ('false', 'no', 'off'):
            return False
        
        # Null
        if value.lower() in ('null', '~', ''):
            return None
        
        # Integer
        try:
            return int(value)
        except ValueError:
            pass
        
        # Float
        try:
            return float(value)
        except ValueError:
            pass
        
        return value


class TemplateEngine:
    """Simple template engine for variable substitution."""
    
    @staticmethod
    def render(template: str, context: dict) -> str:
        """Render template with variable substitution."""
        if not isinstance(template, str):
            return template
        
        # Handle {{variable}} syntax
        pattern = r'\{\{\s*([\w\.]+)\s*\}\}'
        
        def replace_var(match):
            var_path = match.group(1)
            value = TemplateEngine._get_nested_value(context, var_path)
            return str(value) if value is not None else match.group(0)
        
        return re.sub(pattern, replace_var, template)
    
    @staticmethod
    def render_dict(data: dict, context: dict) -> dict:
        """Recursively render all string values in a dict."""
        result = {}
        for key, value in data.items():
            if isinstance(value, str):
                result[key] = TemplateEngine.render(value, context)
            elif isinstance(value, dict):
                result[key] = TemplateEngine.render_dict(value, context)
            elif isinstance(value, list):
                result[key] = TemplateEngine.render_list(value, context)
            else:
                result[key] = value
        return result
    
    @staticmethod
    def render_list(data: list, context: dict) -> list:
        """Recursively render all string values in a list."""
        result = []
        for item in data:
            if isinstance(item, str):
                result.append(TemplateEngine.render(item, context))
            elif isinstance(item, dict):
                result.append(TemplateEngine.render_dict(item, context))
            elif isinstance(item, list):
                result.append(TemplateEngine.render_list(item, context))
            else:
                result.append(item)
        return result
    
    @staticmethod
    def _get_nested_value(data: dict, path: str) -> Any:
        """Get value from nested dict using dot notation."""
        keys = path.split('.')
        value = data
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return None
        return value


class JSONPath:
    """Simple JSONPath extractor."""
    
    @staticmethod
    def extract(data: Any, path: str) -> Any:
        """Extract value from data using simplified JSONPath."""
        if not path:
            return data
        
        # Remove leading $.
        if path.startswith('$.'):
            path = path[2:]
        elif path.startswith('$'):
            path = path[1:]
        
        if not path:
            return data
        
        parts = []
        current = ""
        in_brackets = False
        
        for char in path:
            if char == '[':
                if current:
                    parts.append(current)
                    current = ""
                in_brackets = True
            elif char == ']' and in_brackets:
                parts.append(f"[{current}]")
                current = ""
                in_brackets = False
            elif char == '.' and not in_brackets:
                if current:
                    parts.append(current)
                    current = ""
            else:
                current += char
        
        if current:
            parts.append(current)
        
        result = data
        for part in parts:
            if part.startswith('[') and part.endswith(']'):
                # Array index
                try:
                    idx = int(part[1:-1])
                    if isinstance(result, list) and 0 <= idx < len(result):
                        result = result[idx]
                    else:
                        return None
                except ValueError:
                    return None
            else:
                # Object key
                if isinstance(result, dict) and part in result:
                    result = result[part]
                else:
                    return None
        
        return result


class HTTPClient:
    """HTTP client using only standard library."""
    
    def __init__(self, timeout: int = 30, verify_ssl: bool = True):
        self.timeout = timeout
        self.verify_ssl = verify_ssl
    
    def request(
        self,
        method: str,
        url: str,
        headers: Optional[dict] = None,
        body: Optional[str] = None,
        params: Optional[dict] = None
    ) -> dict:
        """Make HTTP request and return response."""
        # Add query parameters
        if params:
            query = urllib.parse.urlencode(params)
            url = f"{url}?{query}" if '?' not in url else f"{url}&{query}"
        
        # Create request
        req = urllib.request.Request(url, method=method.upper())
        
        # Add headers
        if headers:
            for key, value in headers.items():
                req.add_header(key, value)
        
        # Add body
        if body:
            req.data = body.encode('utf-8')
        
        # Create SSL context
        if not self.verify_ssl:
            ssl_context = ssl.create_default_context()
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE
        else:
            ssl_context = None
        
        # Make request
        start_time = datetime.now()
        try:
            if ssl_context:
                response = urllib.request.urlopen(req, timeout=self.timeout, context=ssl_context)
            else:
                response = urllib.request.urlopen(req, timeout=self.timeout)
            
            elapsed = (datetime.now() - start_time).total_seconds() * 1000
            
            # Read response
            body_content = response.read().decode('utf-8')
            
            # Try to parse as JSON
            try:
                parsed_body = json.loads(body_content)
            except json.JSONDecodeError:
                parsed_body = body_content
            
            return {
                'status': response.status,
                'reason': response.reason,
                'headers': dict(response.headers),
                'body': parsed_body,
                'raw_body': body_content,
                'elapsed_ms': round(elapsed, 2),
                'url': response.url
            }
            
        except urllib.error.HTTPError as e:
            elapsed = (datetime.now() - start_time).total_seconds() * 1000
            body_content = e.read().decode('utf-8') if e.fp else ""
            
            try:
                parsed_body = json.loads(body_content)
            except json.JSONDecodeError:
                parsed_body = body_content
            
            return {
                'status': e.code,
                'reason': e.reason,
                'headers': dict(e.headers) if e.headers else {},
                'body': parsed_body,
                'raw_body': body_content,
                'elapsed_ms': round(elapsed, 2),
                'url': url,
                'error': True
            }
        except Exception as e:
            elapsed = (datetime.now() - start_time).total_seconds() * 1000
            return {
                'status': 0,
                'reason': str(e),
                'headers': {},
                'body': None,
                'raw_body': str(e),
                'elapsed_ms': round(elapsed, 2),
                'url': url,
                'error': True
            }


class OutputFormatter:
    """Format HTTP response output."""
    
    @staticmethod
    def format_status(status: int) -> str:
        """Format status code with color."""
        if 200 <= status < 300:
            return colorize(f"✓ {status}", Colors.GREEN)
        elif 300 <= status < 400:
            return colorize(f"↪ {status}", Colors.YELLOW)
        elif 400 <= status < 500:
            return colorize(f"✗ {status}", Colors.YELLOW)
        elif status >= 500:
            return colorize(f"✗ {status}", Colors.RED)
        else:
            return colorize(f"? {status}", Colors.RED)
    
    @staticmethod
    def print_response(response: dict, verbose: bool = False, format_type: str = 'json'):
        """Print formatted response."""
        status_str = OutputFormatter.format_status(response['status'])
        elapsed = colorize(f"{response['elapsed_ms']}ms", Colors.CYAN)
        
        print(f"\n{Colors.BOLD}Response:{Colors.RESET} {status_str} | {elapsed}")
        print(f"{Colors.DIM}URL: {response['url']}{Colors.RESET}")
        
        if verbose:
            print(f"\n{Colors.BOLD}Headers:{Colors.RESET}")
            for key, value in response['headers'].items():
                print(f"  {colorize(key, Colors.YELLOW)}: {value}")
        
        print(f"\n{Colors.BOLD}Body:{Colors.RESET}")
        body = response.get('body')
        
        if isinstance(body, (dict, list)):
            print(OutputFormatter.format_json(body))
        else:
            print(body)
    
    @staticmethod
    def format_json(data: Any, indent: int = 2) -> str:
        """Format JSON with colors."""
        json_str = json.dumps(data, indent=indent, ensure_ascii=False)
        
        # Simple syntax highlighting
        lines = json_str.split('\n')
        colored_lines = []
        
        for line in lines:
            colored_line = line
            
            # Highlight keys
            colored_line = re.sub(
                r'"([^"]+)":',
                lambda m: f'"{colorize(m.group(1), Colors.YELLOW)}":',
                colored_line
            )
            
            # Highlight strings
            colored_line = re.sub(
                r': "([^"]*)"',
                lambda m: f': "{colorize(m.group(1), Colors.GREEN)}"',
                colored_line
            )
            
            # Highlight numbers
            colored_line = re.sub(
                r': (\d+\.?\d*)',
                lambda m: f': {colorize(m.group(1), Colors.CYAN)}',
                colored_line
            )
            
            # Highlight booleans and null
            colored_line = re.sub(
                r': (true|false|null)',
                lambda m: f': {colorize(m.group(1), Colors.MAGENTA)}',
                colored_line
            )
            
            colored_lines.append(colored_line)
        
        return '\n'.join(colored_lines)
    
    @staticmethod
    def print_table(headers: list, rows: list):
        """Print data as table."""
        # Calculate column widths
        widths = [len(h) for h in headers]
        for row in rows:
            for i, cell in enumerate(row):
                widths[i] = max(widths[i], len(str(cell)))
        
        # Print header
        header_line = " | ".join(
            colorize(h.ljust(widths[i]), Colors.BOLD + Colors.CYAN)
            for i, h in enumerate(headers)
        )
        print(header_line)
        print("-" * len(header_line))
        
        # Print rows
        for row in rows:
            print(" | ".join(
                str(cell).ljust(widths[i])
                for i, cell in enumerate(row)
            ))


class ConfigLoader:
    """Load and manage HTTPForge configuration."""
    
    DEFAULT_CONFIG = """# HTTPForge Configuration
# 轻量级HTTP API测试配置

# Global settings
global:
  base_url: https://jsonplaceholder.typicode.com
  headers:
    Content-Type: application/json
    User-Agent: HTTPForge/1.0

# Environment configurations
environments:
  dev:
    base_url: http://localhost:3000
    timeout: 30
  
  staging:
    base_url: https://staging.api.example.com
    timeout: 30
  
  prod:
    base_url: https://api.example.com
    timeout: 60

# Request definitions
requests:
  # Example: Get all users
  get-users:
    method: GET
    url: /users
    description: Get all users
  
  # Example: Get user by ID
  get-user:
    method: GET
    url: /users/{{id}}
    description: Get user by ID
    params:
      id: 1
  
  # Example: Create user
  create-user:
    method: POST
    url: /users
    description: Create a new user
    body:
      name: John Doe
      email: john@example.com
  
  # Example: Chain requests
  create-and-verify:
    method: POST
    url: /users
    description: Create user and verify
    body:
      name: Test User
      email: test@example.com
    chain:
      - extract: $.id
        as: user_id
      - request: get-user
        params:
          id: "{{user_id}}"
"""
    
    def __init__(self, config_path: str = "httpforge.yaml"):
        self.config_path = Path(config_path)
        self.config = {}
        self.variables = {}
    
    def load(self) -> dict:
        """Load configuration from file."""
        if not self.config_path.exists():
            self._create_default_config()
        
        content = self.config_path.read_text(encoding='utf-8')
        self.config = SimpleYAML.load(content)
        return self.config
    
    def _create_default_config(self):
        """Create default configuration file."""
        self.config_path.write_text(self.DEFAULT_CONFIG, encoding='utf-8')
        print(colorize(f"✓ Created default config: {self.config_path}", Colors.GREEN))
    
    def get_environment_config(self, env: str) -> dict:
        """Get environment-specific configuration."""
        envs = self.config.get('environments', {})
        return envs.get(env, {})
    
    def get_request(self, name: str) -> Optional[dict]:
        """Get request definition by name."""
        requests = self.config.get('requests', {})
        return requests.get(name)
    
    def get_global_config(self) -> dict:
        """Get global configuration."""
        return self.config.get('global', {})


class HTTPForge:
    """Main HTTPForge application."""
    
    def __init__(self, config_path: str = "httpforge.yaml"):
        self.config_loader = ConfigLoader(config_path)
        self.client = HTTPClient()
        self.formatter = OutputFormatter()
        self.variables = {}
    
    def run(self):
        """Run HTTPForge CLI."""
        parser = argparse.ArgumentParser(
            description="HTTPForge - Lightweight HTTP API Testing CLI",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  httpforge init              Create default configuration file
  httpforge list              List all available requests
  httpforge run get-users     Execute a request
  httpforge run get-user -p id=1 -e dev
  httpforge run create-user -v
            """
        )
        
        parser.add_argument('--version', action='version', version=f'%(prog)s {__version__}')
        parser.add_argument('-c', '--config', default='httpforge.yaml', help='Config file path')
        parser.add_argument('-e', '--env', default='dev', help='Environment (dev/staging/prod)')
        
        subparsers = parser.add_subparsers(dest='command', help='Available commands')
        
        # Init command
        init_parser = subparsers.add_parser('init', help='Initialize configuration file')
        
        # List command
        list_parser = subparsers.add_parser('list', help='List all requests')
        
        # Run command
        run_parser = subparsers.add_parser('run', help='Execute a request')
        run_parser.add_argument('request', help='Request name')
        run_parser.add_argument('-p', '--param', action='append', help='Request parameters (key=value)')
        run_parser.add_argument('-v', '--verbose', action='store_true', help='Verbose output')
        run_parser.add_argument('-f', '--format', choices=['json', 'table', 'raw'], default='json', help='Output format')
        
        # Quick command
        quick_parser = subparsers.add_parser('quick', help='Quick HTTP request')
        quick_parser.add_argument('url', help='URL to request')
        quick_parser.add_argument('-X', '--method', default='GET', help='HTTP method')
        quick_parser.add_argument('-H', '--header', action='append', help='Headers')
        quick_parser.add_argument('-d', '--data', help='Request body')
        quick_parser.add_argument('-v', '--verbose', action='store_true', help='Verbose output')
        
        args = parser.parse_args()
        
        if not args.command:
            print_logo()
            parser.print_help()
            return
        
        # Update config path if provided
        if args.config:
            self.config_loader = ConfigLoader(args.config)
        
        # Execute command
        if args.command == 'init':
            self.cmd_init()
        elif args.command == 'list':
            self.cmd_list()
        elif args.command == 'run':
            self.cmd_run(args)
        elif args.command == 'quick':
            self.cmd_quick(args)
    
    def cmd_init(self):
        """Initialize configuration."""
        print_logo()
        self.config_loader._create_default_config()
        print(colorize("\n✓ Configuration file created successfully!", Colors.GREEN))
        print(f"\nEdit {colorize('httpforge.yaml', Colors.YELLOW)} to define your API requests.")
    
    def cmd_list(self):
        """List all requests."""
        print_logo()
        config = self.config_loader.load()
        requests = config.get('requests', {})
        
        if not requests:
            print(colorize("No requests defined in configuration.", Colors.YELLOW))
            return
        
        print(f"\n{Colors.BOLD}Available Requests:{Colors.RESET}\n")
        
        rows = []
        for name, req in requests.items():
            method = req.get('method', 'GET')
            url = req.get('url', '')
            desc = req.get('description', '')
            
            method_color = {
                'GET': Colors.GREEN,
                'POST': Colors.BLUE,
                'PUT': Colors.YELLOW,
                'PATCH': Colors.MAGENTA,
                'DELETE': Colors.RED
            }.get(method, Colors.WHITE)
            
            rows.append([
                colorize(name, Colors.CYAN),
                colorize(method, method_color),
                url[:40] + ('...' if len(url) > 40 else ''),
                desc[:30] + ('...' if len(desc) > 30 else '')
            ])
        
        self.formatter.print_table(['Name', 'Method', 'URL', 'Description'], rows)
        print()
    
    def cmd_run(self, args):
        """Execute a request."""
        config = self.config_loader.load()
        
        # Get environment config
        env_config = self.config_loader.get_environment_config(args.env)
        global_config = self.config_loader.get_global_config()
        
        # Get request definition
        request_def = self.config_loader.get_request(args.request)
        if not request_def:
            print(colorize(f"✗ Request '{args.request}' not found", Colors.RED))
            sys.exit(1)
        
        # Build context for template rendering
        context = {
            **global_config,
            **env_config,
            **self.variables
        }
        
        # Parse CLI parameters
        if args.param:
            for param in args.param:
                if '=' in param:
                    key, value = param.split('=', 1)
                    context[key] = value
        
        # Build URL
        base_url = env_config.get('base_url') or global_config.get('base_url', '')
        url_path = TemplateEngine.render(request_def.get('url', ''), context)
        url = urllib.parse.urljoin(base_url, url_path)
        
        # Build headers
        headers = {}
        headers.update(global_config.get('headers', {}))
        headers.update(request_def.get('headers', {}))
        headers = TemplateEngine.render_dict(headers, context)
        
        # Build body
        body = None
        if 'body' in request_def:
            body_dict = TemplateEngine.render_dict(request_def['body'], context)
            body = json.dumps(body_dict)
        
        # Build query params
        params = {}
        if 'params' in request_def:
            params.update(request_def['params'])
        params = TemplateEngine.render_dict(params, context)
        
        # Print request info
        method = request_def.get('method', 'GET')
        method_color = {
            'GET': Colors.GREEN,
            'POST': Colors.BLUE,
            'PUT': Colors.YELLOW,
            'PATCH': Colors.MAGENTA,
            'DELETE': Colors.RED
        }.get(method, Colors.WHITE)
        
        print(f"\n{Colors.BOLD}Request:{Colors.RESET} {colorize(method, method_color)} {url}")
        
        if args.verbose:
            print(f"\n{Colors.BOLD}Headers:{Colors.RESET}")
            for key, value in headers.items():
                print(f"  {colorize(key, Colors.YELLOW)}: {value}")
            if body:
                print(f"\n{Colors.BOLD}Body:{Colors.RESET}")
                print(self.formatter.format_json(json.loads(body)))
        
        # Make request
        response = self.client.request(method, url, headers, body, params)
        
        # Print response
        self.formatter.print_response(response, args.verbose)
        
        # Handle chain requests
        chain = request_def.get('chain', [])
        if chain and not response.get('error'):
            for chain_step in chain:
                self._handle_chain_step(chain_step, response, args)
        
        # Exit with error code if request failed
        if response.get('error') or response['status'] >= 400:
            sys.exit(1)
    
    def _handle_chain_step(self, step: dict, prev_response: dict, args):
        """Handle a chain step."""
        if 'extract' in step:
            # Extract value from response
            value = JSONPath.extract(prev_response.get('body'), step['extract'])
            if value is not None and 'as' in step:
                self.variables[step['as']] = value
                print(f"\n{Colors.DIM}Extracted: {step['as']} = {value}{Colors.RESET}")
        
        if 'request' in step:
            # Execute chained request
            print(f"\n{Colors.BOLD}Chained Request:{Colors.RESET} {step['request']}")
            # Update args and call cmd_run recursively
            args.request = step['request']
            if 'params' in step:
                for key, value in step['params'].items():
                    args.param = args.param or []
                    args.param.append(f"{key}={value}")
            self.cmd_run(args)
    
    def cmd_quick(self, args):
        """Execute quick HTTP request."""
        print_logo()
        
        # Parse headers
        headers = {}
        if args.header:
            for header in args.header:
                if ':' in header:
                    key, value = header.split(':', 1)
                    headers[key.strip()] = value.strip()
        
        # Add content-type for body
        if args.data and 'Content-Type' not in headers:
            headers['Content-Type'] = 'application/json'
        
        # Print request info
        method = args.method.upper()
        method_color = {
            'GET': Colors.GREEN,
            'POST': Colors.BLUE,
            'PUT': Colors.YELLOW,
            'PATCH': Colors.MAGENTA,
            'DELETE': Colors.RED
        }.get(method, Colors.WHITE)
        
        print(f"\n{Colors.BOLD}Quick Request:{Colors.RESET} {colorize(method, method_color)} {args.url}")
        
        # Make request
        response = self.client.request(method, args.url, headers, args.data)
        
        # Print response
        self.formatter.print_response(response, args.verbose)
        
        if response.get('error'):
            sys.exit(1)


def main():
    """Entry point."""
    try:
        app = HTTPForge()
        app.run()
    except KeyboardInterrupt:
        print(colorize("\n\n✗ Interrupted by user", Colors.YELLOW))
        sys.exit(130)
    except Exception as e:
        print(colorize(f"\n✗ Error: {e}", Colors.RED))
        sys.exit(1)


if __name__ == '__main__':
    main()
