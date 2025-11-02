"""
Tier 1 API: Code Execution
Provides sandboxed code execution for AI assistants
"""
import subprocess
import tempfile
import os
from pathlib import Path
from typing import Dict, Any
import asyncio


class CodeExecutionService:
    """Sandboxed code execution service"""
    
    def __init__(self, timeout: int = 30, max_output_size: int = 100000):
        self.timeout = timeout
        self.max_output_size = max_output_size
    
    async def execute_code(self, language: str, code: str) -> Dict[str, Any]:
        """
        Execute code in a sandboxed environment.
        
        Args:
            language: Programming language ('python', 'javascript', or 'shell')
            code: Code to execute
            
        Returns:
            Dict with stdout, stderr, exit code, and execution status
        """
        try:
            language = language.lower()
            
            if language not in ['python', 'javascript', 'shell', 'bash']:
                return {
                    "error": f"Unsupported language: {language}. Supported: python, javascript, shell"
                }
            
            with tempfile.TemporaryDirectory() as tmpdir:
                tmpdir_path = Path(tmpdir)
                
                if language == 'python':
                    result = await self._execute_python(code, tmpdir_path)
                elif language == 'javascript':
                    result = await self._execute_javascript(code, tmpdir_path)
                elif language in ['shell', 'bash']:
                    result = await self._execute_shell(code, tmpdir_path)
                else:
                    result = {"error": f"Language not implemented: {language}"}
                
                return result
        except Exception as e:
            return {"error": f"Execution failed: {str(e)}"}
    
    async def _execute_python(self, code: str, tmpdir: Path) -> Dict[str, Any]:
        """Execute Python code"""
        code_file = tmpdir / "script.py"
        code_file.write_text(code)
        
        try:
            process = await asyncio.create_subprocess_exec(
                'python', str(code_file),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=tmpdir
            )
            
            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=self.timeout
                )
            except asyncio.TimeoutError:
                process.kill()
                return {
                    "stdout": "",
                    "stderr": f"Execution timed out after {self.timeout} seconds",
                    "exit_code": -1,
                    "status": "timeout"
                }
            
            stdout_text = stdout.decode('utf-8', errors='replace')[:self.max_output_size]
            stderr_text = stderr.decode('utf-8', errors='replace')[:self.max_output_size]
            
            return {
                "stdout": stdout_text,
                "stderr": stderr_text,
                "exit_code": process.returncode,
                "status": "success" if process.returncode == 0 else "error"
            }
        except Exception as e:
            return {
                "stdout": "",
                "stderr": str(e),
                "exit_code": -1,
                "status": "error"
            }
    
    async def _execute_javascript(self, code: str, tmpdir: Path) -> Dict[str, Any]:
        """Execute JavaScript code with Node.js"""
        code_file = tmpdir / "script.js"
        code_file.write_text(code)
        
        try:
            process = await asyncio.create_subprocess_exec(
                'node', str(code_file),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=tmpdir
            )
            
            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=self.timeout
                )
            except asyncio.TimeoutError:
                process.kill()
                return {
                    "stdout": "",
                    "stderr": f"Execution timed out after {self.timeout} seconds",
                    "exit_code": -1,
                    "status": "timeout"
                }
            
            stdout_text = stdout.decode('utf-8', errors='replace')[:self.max_output_size]
            stderr_text = stderr.decode('utf-8', errors='replace')[:self.max_output_size]
            
            return {
                "stdout": stdout_text,
                "stderr": stderr_text,
                "exit_code": process.returncode,
                "status": "success" if process.returncode == 0 else "error"
            }
        except FileNotFoundError:
            return {
                "stdout": "",
                "stderr": "Node.js not found. Install Node.js to execute JavaScript.",
                "exit_code": -1,
                "status": "error"
            }
        except Exception as e:
            return {
                "stdout": "",
                "stderr": str(e),
                "exit_code": -1,
                "status": "error"
            }
    
    async def _execute_shell(self, code: str, tmpdir: Path) -> Dict[str, Any]:
        """Execute shell script"""
        code_file = tmpdir / "script.sh"
        code_file.write_text(code)
        code_file.chmod(0o755)
        
        try:
            process = await asyncio.create_subprocess_exec(
                'bash', str(code_file),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=tmpdir
            )
            
            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=self.timeout
                )
            except asyncio.TimeoutError:
                process.kill()
                return {
                    "stdout": "",
                    "stderr": f"Execution timed out after {self.timeout} seconds",
                    "exit_code": -1,
                    "status": "timeout"
                }
            
            stdout_text = stdout.decode('utf-8', errors='replace')[:self.max_output_size]
            stderr_text = stderr.decode('utf-8', errors='replace')[:self.max_output_size]
            
            return {
                "stdout": stdout_text,
                "stderr": stderr_text,
                "exit_code": process.returncode,
                "status": "success" if process.returncode == 0 else "error"
            }
        except Exception as e:
            return {
                "stdout": "",
                "stderr": str(e),
                "exit_code": -1,
                "status": "error"
            }
    
    def install_package(self, language: str, package_name: str) -> Dict[str, Any]:
        """
        Install a package for the specified language.
        
        Args:
            language: Programming language ('python' or 'javascript')
            package_name: Package name to install
            
        Returns:
            Dict with installation status
        """
        try:
            language = language.lower()
            
            if language == 'python':
                cmd = ['pip', 'install', package_name]
            elif language == 'javascript':
                cmd = ['npm', 'install', '-g', package_name]
            else:
                return {"error": f"Package installation not supported for: {language}"}
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120
            )
            
            return {
                "package": package_name,
                "language": language,
                "status": "success" if result.returncode == 0 else "error",
                "stdout": result.stdout[:1000],
                "stderr": result.stderr[:1000],
                "exit_code": result.returncode
            }
        except subprocess.TimeoutExpired:
            return {
                "error": "Package installation timed out",
                "package": package_name,
                "status": "timeout"
            }
        except Exception as e:
            return {"error": f"Installation failed: {str(e)}"}
