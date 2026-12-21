# Put evidence on a ticket

The ticket gets the one to three most telling items: a frame, a strip, a short clip, a screenshot or a log excerpt. The originals stay where the project's `ALEGRESTACK.md` keeps evidence. Never attach the whole folder.

## Upload one file

The Linear connector uploads through a signed URL. Finish one file before you start the next, because a signed URL expires after 60 seconds.

1. Read the exact size in bytes: `stat -f %z <file>` on macOS, `stat -c %s <file>` on Linux.
2. Call `prepare_attachment_upload` with the issue, the file name, the content type and that exact size. Give it a `title` that says what the item shows, not the file name ("Titles move with their pages; the eye stays").
3. Within 60 seconds, send the raw bytes with `PUT` to `uploadRequest.url`. Send every header in `uploadRequest.headers` verbatim, with its exact casing. Do not encode or transform the file.

   ```sh
   curl -X PUT --data-binary @"$file" \
     -H "content-type: <from uploadRequest.headers>" \
     -H "<every other returned header, verbatim>" \
     "<uploadRequest.url>"
   ```

4. After the `PUT` succeeds, call `create_attachment_from_upload` with the issue and the returned `assetUrl`, and the same title.
5. If the `PUT` returns 403 or the URL expired, start again at step 2. A missing or changed header returns 403.

To show an image inside a comment or description instead of in the issue's resources, use `prepare_file_upload`, the same `PUT`, and then put the returned Markdown or `assetUrl` in the comment body.

## After the upload

Read the issue back and check that each attachment is present with its title. Do not also add the upload URL to the issue's links: the upload already creates that link.
