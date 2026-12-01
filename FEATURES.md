# loadframebuffer — features

| Command / API | Description |
|---|---|
| `lfb_image_show <device_filepath> <image_filepath>` | Display one image on a Linux framebuffer (e.g. `/dev/fb0`). Exits after any key is pressed on stdin. |
| `lfb.image.helper.display_image` | Load, orient, letterbox, optionally add slideshow gutter, and write pixels to a `framebuffer.fb.Framebuffer`. |