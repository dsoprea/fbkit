# loadframebuffer — features

| Command / API | Description |
|---|---|
| `lfb_image_show <device_filepath> <image_filepath>` | Display one image on a Linux framebuffer. Exits after any key on stdin. |
| `fbk.image.helper.display_image` | Load, orient, letterbox, optional gutter, write to `framebuffer.fb.Framebuffer`. |
| `fbk.console.input.navigation_keyboard_session` | Hold stdin in cbreak for repeated key polls during a show loop. |
| `fbk.console.input.read_navigation_key` | One-shot key wait (opens and closes a cbreak session). |
| `fbk.console.session.console_show_session` | Context manager: disable VT blanking and hide cursor for kiosk mode. |
| `fbk.console.stderr.stderr_is_interactive_tty` / `stream_is_interactive_tty` | Detect console TTY streams. |
| `fbk.console.stderr.write_line_safe` | Log a line only when stream is not the interactive console. |
| `fbk.console.keepalive.wait_with_keepalive` | Poll for keys with periodic redraw and `sync_geometry`. |
| `fbk.framebuffer.kiosk.framebuffer_kiosk` | Open `/dev/fb*`, VT session, and `close()`. |
| `fbk.style.fonts.load_ui_font` / `load_ui_font_bold` | TrueType or default bitmap font for PIL overlays. |
| `fbk.widget.countdown_spinner.compose_refresh_status` | Bottom-right clock; optional `loading` or `countdown` modes. |
| `fbk.widget.toast.compose_toast_message` | Bottom toast bar over a full-screen image. |