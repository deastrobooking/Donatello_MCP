"""
Tier 1 API: Filesystem Access
Provides safe filesystem operations for AI assistants
"""
import os
from pathlib import Path
from typing import List, Dict, Any
import json


class FilesystemService:
    """Filesystem access service with safety constraints"""
    
    def __init__(self, workspace_root: str = "/home/runner/workspace"):
        self.workspace_root = Path(workspace_root).resolve()
        self.max_file_size = 10 * 1024 * 1024
    
    def _is_safe_path(self, path: str) -> bool:
        """Check if path is within workspace and safe to access"""
        try:
            resolved = Path(path).resolve()
            return resolved.is_relative_to(self.workspace_root)
        except Exception:
            return False
    
    def read_file(self, path: str) -> Dict[str, Any]:
        """
        Read content from a file.
        
        Args:
            path: Path to file (relative or absolute within workspace)
            
        Returns:
            Dict with content and metadata
        """
        try:
            if not self._is_safe_path(path):
                return {"error": "Path outside workspace or invalid"}
            
            file_path = Path(path)
            
            if not file_path.exists():
                return {"error": f"File not found: {path}"}
            
            if file_path.stat().st_size > self.max_file_size:
                return {"error": f"File too large (max 10MB)"}
            
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                is_binary = False
            except UnicodeDecodeError:
                with open(file_path, 'rb') as f:
                    content = f.read().hex()
                is_binary = True
            
            return {
                "path": str(file_path),
                "content": content,
                "size": file_path.stat().st_size,
                "is_binary": is_binary,
                "modified": file_path.stat().st_mtime
            }
        except Exception as e:
            return {"error": f"Failed to read file: {str(e)}"}
    
    def write_file(self, path: str, content: str) -> Dict[str, Any]:
        """
        Write content to a file (creates or overwrites).
        
        Args:
            path: Path to file
            content: Content to write
            
        Returns:
            Dict with success status and metadata
        """
        try:
            if not self.workspace_root:
                return {"error": "Workspace root not set"}
            
            file_path = Path(path)
            
            if not file_path.is_absolute():
                file_path = self.workspace_root / file_path
            
            if not self._is_safe_path(str(file_path)):
                return {"error": "Path outside workspace or invalid"}
            
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return {
                "success": True,
                "path": str(file_path),
                "size": file_path.stat().st_size
            }
        except Exception as e:
            return {"error": f"Failed to write file: {str(e)}"}
    
    def list_directory(self, path: str = ".", recursive: bool = False, max_depth: int = 3) -> Dict[str, Any]:
        """
        List files and directories in a path.
        
        Args:
            path: Directory path
            recursive: Whether to list recursively
            max_depth: Maximum recursion depth
            
        Returns:
            Dict with list of files and directories
        """
        try:
            if not self._is_safe_path(path):
                return {"error": "Path outside workspace or invalid"}
            
            dir_path = Path(path)
            
            if not dir_path.exists():
                return {"error": f"Directory not found: {path}"}
            
            if not dir_path.is_dir():
                return {"error": f"Not a directory: {path}"}
            
            files = []
            directories = []
            
            if recursive:
                for item in dir_path.rglob('*'):
                    if item.is_dir():
                        directories.append(str(item.relative_to(dir_path)))
                    else:
                        files.append({
                            "path": str(item.relative_to(dir_path)),
                            "size": item.stat().st_size,
                            "modified": item.stat().st_mtime
                        })
            else:
                for item in dir_path.iterdir():
                    if item.is_dir():
                        directories.append(item.name)
                    else:
                        files.append({
                            "name": item.name,
                            "size": item.stat().st_size,
                            "modified": item.stat().st_mtime
                        })
            
            return {
                "path": str(dir_path),
                "files": files,
                "directories": directories,
                "total_files": len(files),
                "total_directories": len(directories)
            }
        except Exception as e:
            return {"error": f"Failed to list directory: {str(e)}"}
    
    def search_files(self, query: str, path: str = ".", file_pattern: str = "*") -> Dict[str, Any]:
        """
        Search for files containing specific text.
        
        Args:
            query: Text to search for
            path: Directory to search in
            file_pattern: File pattern to match (e.g., "*.py")
            
        Returns:
            Dict with list of files containing the query
        """
        try:
            if not self._is_safe_path(path):
                return {"error": "Path outside workspace or invalid"}
            
            dir_path = Path(path)
            
            if not dir_path.exists():
                return {"error": f"Directory not found: {path}"}
            
            matches = []
            
            for file_path in dir_path.rglob(file_pattern):
                if file_path.is_file():
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                            if query.lower() in content.lower():
                                lines_with_match = [
                                    (i + 1, line.strip())
                                    for i, line in enumerate(content.split('\n'))
                                    if query.lower() in line.lower()
                                ]
                                matches.append({
                                    "file": str(file_path.relative_to(dir_path)),
                                    "matches": len(lines_with_match),
                                    "lines": lines_with_match[:5]
                                })
                    except (UnicodeDecodeError, PermissionError):
                        continue
            
            return {
                "query": query,
                "path": str(dir_path),
                "pattern": file_pattern,
                "files_found": len(matches),
                "results": matches
            }
        except Exception as e:
            return {"error": f"Failed to search files: {str(e)}"}
