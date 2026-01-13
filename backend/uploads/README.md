# Uploads Directory

This directory stores user-uploaded files.

## Configuration

- **Maximum file size**: 10MB
- **Allowed file types**:
  - Images: `.jpg`, `.jpeg`, `.png`, `.gif`, `.webp`, `.svg`
  - Documents: `.pdf`, `.doc`, `.docx`, `.xls`, `.xlsx`, `.ppt`, `.pptx`, `.txt`, `.csv`, `.md`
  - Archives: `.zip`, `.tar`, `.gz`

## File Naming

Files are automatically renamed with a UUID to prevent conflicts and enhance security:
- Original filename: `document.pdf`
- Stored filename: `a1b2c3d4-e5f6-7890-abcd-ef1234567890.pdf`

## Security

- File extensions are validated before upload
- File size is checked during upload
- Files are stored with unique names to prevent overwrites
- Only file owners (and superusers) can download or delete files

## Cleanup

This directory should be backed up regularly. Consider implementing:
- Automatic cleanup of orphaned files
- File expiration policies
- Cloud storage migration for production use
