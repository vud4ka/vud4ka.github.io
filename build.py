"""Builds index.html from config.json + template.html.

Usage: python build.py
Config fields: nick, bio, avatar, repo (optional), socials[], buttons[].
Button/social types with ready icons: telegram, x, pinterest, instagram,
facebook, patreon, image, web. Unknown type falls back to "web".
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))

ICONS = {
    "telegram": '<svg viewBox="0 0 24 24"><path d="M21.9 4.6c.2-1-.6-1.7-1.5-1.3L2.7 9.9c-1 .4-1 1.8.1 2.1l4.3 1.4 1.6 5.2c.3.9 1.4 1.1 2 .4l2.3-2.4 4.4 3.2c.8.6 1.9.2 2.2-.8l2.3-14.4zM8.5 12.6l9.9-6.1c.2-.1.4.2.2.3l-8 7.3-.3 3.1-1.8-4.6z"/></svg>',
    "x": '<svg viewBox="0 0 24 24"><path d="M18.9 2H22l-6.8 7.8L23.3 22h-6.3l-4.9-6.4L6.4 22H3.2l7.3-8.3L1 2h6.5l4.5 5.9L18.9 2zm-1.1 18h1.7L7.6 3.8H5.7L17.8 20z"/></svg>',
    "pinterest": '<svg viewBox="0 0 24 24"><path d="M12 2C6.5 2 2 6.5 2 12c0 4.1 2.5 7.6 6 9.2-.1-.8-.2-2 0-2.9l1.2-4.9s-.3-.6-.3-1.4c0-1.3.8-2.3 1.7-2.3.8 0 1.2.6 1.2 1.3 0 .8-.5 2-.8 3.1-.2.9.5 1.7 1.4 1.7 1.7 0 3-1.8 3-4.4 0-2.3-1.6-3.9-4-3.9-2.7 0-4.3 2-4.3 4.1 0 .8.3 1.7.7 2.1.1.1.1.2.1.3l-.2.9c0 .3-.2.4-.5.2-1.2-.6-2-2.4-2-3.9 0-3.2 2.3-6.1 6.7-6.1 3.5 0 6.2 2.5 6.2 5.8 0 3.5-2.2 6.3-5.2 6.3-1 0-2-.5-2.3-1.1l-.6 2.4c-.2.8-.8 1.9-1.2 2.5.9.3 1.9.4 2.9.4 5.5 0 10-4.5 10-10S17.5 2 12 2z"/></svg>',
    "instagram": '<svg viewBox="0 0 24 24"><path d="M12 2.2c3.2 0 3.6 0 4.9.1 3.3.1 4.8 1.7 4.9 4.9.1 1.3.1 1.6.1 4.8s0 3.6-.1 4.8c-.1 3.2-1.7 4.8-4.9 4.9-1.3.1-1.6.1-4.9.1-3.2 0-3.6 0-4.8-.1-3.3-.1-4.8-1.7-4.9-4.9-.1-1.3-.1-1.6-.1-4.8s0-3.6.1-4.8C2.4 4 4 2.4 7.2 2.3c1.2-.1 1.6-.1 4.8-.1zM12 0C8.7 0 8.3 0 7.1.1 2.7.3.3 2.7.1 7.1 0 8.3 0 8.7 0 12s0 3.7.1 4.9c.2 4.4 2.6 6.8 7 7 1.2.1 1.6.1 4.9.1s3.7 0 4.9-.1c4.4-.2 6.8-2.6 7-7 .1-1.2.1-1.6.1-4.9s0-3.7-.1-4.9c-.2-4.4-2.6-6.8-7-7C15.7 0 15.3 0 12 0zm0 5.8A6.2 6.2 0 105.8 12 6.2 6.2 0 0012 5.8zm0 10.2A4 4 0 1116 12a4 4 0 01-4 4zm6.4-11.8a1.4 1.4 0 11-1.4 1.4 1.4 1.4 0 011.4-1.4z"/></svg>',
    "facebook": '<svg viewBox="0 0 24 24"><path d="M24 12a12 12 0 10-13.9 11.9v-8.4h-3v-3.5h3V9.4c0-3 1.8-4.7 4.5-4.7 1.3 0 2.7.2 2.7.2v3h-1.5c-1.5 0-2 1-2 2v2.4h3.4l-.5 3.5h-2.9v8.4A12 12 0 0024 12z"/></svg>',
    "patreon": '<svg viewBox="0 0 24 24"><path d="M15.4.8c-4.4 0-8 3.6-8 8s3.6 8 8 8 8-3.6 8-8-3.6-8-8-8zM.6.8h3.5v22.4H.6V.8z"/></svg>',
    "image": '<svg viewBox="0 0 24 24"><path d="M21 19V5a2 2 0 00-2-2H5a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2zM8.5 13.5l2.5 3 3.5-4.5 4.5 6H5l3.5-4.5z"/></svg>',
    "web": '<svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 1010 10A10 10 0 0012 2zm7 6h-3a15.6 15.6 0 00-1.4-3.6A8 8 0 0119 8zM12 4a14 14 0 012 4h-4a14 14 0 012-4zM4.3 14a8.2 8.2 0 010-4h3.3a16.5 16.5 0 000 4H4.3zm.7 2h3a15.6 15.6 0 001.4 3.6A8 8 0 015 16zm3-8H5a8 8 0 014.4-3.6A15.6 15.6 0 008 8zm4 12a14 14 0 01-2-4h4a14 14 0 01-2 4zm2.3-6H9.7a14.6 14.6 0 010-4h4.6a14.6 14.6 0 010 4zm.3 5.6A15.6 15.6 0 0016 16h3a8 8 0 01-4.4 3.6zM16.4 14a16.5 16.5 0 000-4h3.3a8.2 8.2 0 010 4h-3.3z"/></svg>',
}


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;"))


def build(config_path=None):
    config_path = config_path or os.path.join(HERE, "config.json")
    with open(config_path, encoding="utf-8") as f:
        cfg = json.load(f)
    with open(os.path.join(HERE, "template.html"), encoding="utf-8") as f:
        tpl = f.read()

    nick = cfg["nick"]
    socials_html = []
    for s in cfg.get("socials", []):
        icon = ICONS.get(s.get("type", "web"), ICONS["web"])
        socials_html.append(
            f'    <a href="{esc(s["url"])}" target="_blank" rel="noopener" title="{esc(s.get("type", "link"))}">\n'
            f'      {icon}\n    </a>')
    buttons_html = []
    for b in cfg.get("buttons", []):
        icon = ICONS.get(b.get("type", "web"), ICONS["web"])
        buttons_html.append(
            f'    <a class="link-btn" href="{esc(b["url"])}" target="_blank" rel="noopener">\n'
            f'      <span class="icon">{icon}</span>\n'
            f'      <span class="label">{esc(b["label"])}</span>\n'
            f'      <span class="dots"><span></span><span></span><span></span></span>\n'
            f'    </a>')

    out = (tpl.replace("{{NICK}}", esc(nick))
              .replace("{{BIO}}", esc(cfg.get("bio", "")))
              .replace("{{AVATAR}}", esc(cfg.get("avatar", "avatar.jpg")))
              .replace("{{SOCIALS_HTML}}", "\n".join(socials_html))
              .replace("{{BUTTONS_HTML}}", "\n".join(buttons_html))
              .replace("{{YEAR}}", time.strftime("%Y")))
    # nickname inside JS share title must stay unescaped-quote-safe; keep simple
    dst = os.path.join(HERE, "index.html")
    with open(dst, "w", encoding="utf-8") as f:
        f.write(out)
    print(f"built index.html for '{nick}' ({len(buttons_html)} buttons, {len(socials_html)} socials)")
    return cfg


if __name__ == "__main__":
    build()
