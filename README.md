# dead-link-checker

Find broken links in Markdown, HTML and text files.

## Use

Needs Python 3.8 or newer. No packages to install.

```
python check_links.py README.md docs/
```
Only 404 and 410 count as broken. Other failures are listed as unsure. It requests every link it finds, so run it on files you trust.
