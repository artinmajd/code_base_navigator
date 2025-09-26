# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-01-25

### Added
- Initial release of Moorcheh Codebase Navigator
- Semantic code search using Moorcheh.ai
- Function-aware chunking for Python, JavaScript, TypeScript, and Java
- Rich metadata extraction (function names, line numbers, code types)
- Multi-language support
- Command-line interface for easy usage
- Virtual environment setup scripts
- Comprehensive documentation

### Features
- Line-based chunking with configurable overlap
- Function context analysis and metadata
- Precise line number tracking for navigation
- Support for 20+ file types
- Intelligent file filtering (excludes build directories, VCS folders)
- Batch document upload to Moorcheh.ai
- Enhanced search result display with function context

### Technical Details
- Modular architecture with separate config, chunker, client, and ingest modules
- Environment-based configuration
- Error handling and validation
- Type hints throughout the codebase
- Clean separation of concerns
