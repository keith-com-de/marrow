# Native tray code

Adapted from [blood-menubar 0.7.0](https://github.com/lucilu1320/blood-menubar/tree/987706848d827ad9b9c4fcca89ed65311897e0d0)
at commit `987706848d827ad9b9c4fcca89ed65311897e0d0`. See [LICENSE](LICENSE).

The D-Bus codec and its tests are from upstream. Marrow supplies RGBA pixels,
flat menus and a shared wait for several icons. Each icon has its own native
item and menu. On Linux each also gets its own connection and numbered bus
name. The Windows slider still queues mouse clicks. The shortcut, portal,
notification, login, panel and text drawing code was removed.
