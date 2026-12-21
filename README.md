# GNOME Solid Color

Set a solid desktop background or a two-color gradient on Ubuntu and other GNOME desktops. Pick a color, click **Apply**, and close the app. GNOME remembers the background across reboots. No tray icon, Shell extension or startup service is required.

## Screenshots

| Solid colors | Gradients |
|:---:|:---:|
| [![Solid colors in the dark theme](docs/screenshots/solid-dark.png)](docs/screenshots/solid-dark.png) | [![Gradient controls in the dark theme](docs/screenshots/gradients-dark.png)](docs/screenshots/gradients-dark.png) |
| [![Solid colors in the light theme](docs/screenshots/solid-light.png)](docs/screenshots/solid-light.png) | [![Gradient controls in the light theme](docs/screenshots/gradients-light.png)](docs/screenshots/gradients-light.png) |

## Install on Ubuntu

Tested on Ubuntu 26.04 LTS with GNOME on Wayland. This independent GTK 3 app uses GNOME desktop settings. Other desktop environments are unsupported.

**[Download GNOME Solid Color 1.1.1 for Ubuntu (.deb)](https://github.com/ninoleto/gnome-solid-color/releases/download/v1.1.1/gnome-solid-color_1.1.1-1_all.deb)** · [SHA-256 checksums](https://github.com/ninoleto/gnome-solid-color/releases/download/v1.1.1/gnome-solid-color-1.1.1-SHA256SUMS.txt) · [Source ZIP](https://github.com/ninoleto/gnome-solid-color/releases/download/v1.1.1/gnome-solid-color-1.1.1-source.zip)

Save the installer in Downloads, close any older version and run

```sh
sudo apt install "$HOME/Downloads/gnome-solid-color_1.1.1-1_all.deb"
```

Open **GNOME Solid Color** from the app menu or run `gnome-solid-color` as your normal user.

## Choose a background

- **Solid colors** — Click a swatch, pick a shade visually, or enter a HEX, RGB or HSV value. Click **Apply color**.
- **Gradients** — Choose Horizontal or Vertical. Click **Start** and pick a swatch, then **End** and pick another. Click **Apply gradient**. Each tab keeps its own draft while the window is open.
- **Pick from screen** — Sample a pixel anywhere on the screen. This requires a desktop portal that supports PickColor.
- **Save gradient** — Keep both colors and the direction for later. **Save selected color** saves just the active endpoint as a swatch.

**Selected** previews your draft. Click **Current desktop** to load the active color or gradient back into the picker without changing your desktop. **Restore wallpaper** brings back the saved wallpaper or the GNOME default if no backup is available.

## Build from source

Run these commands in the repository root on Ubuntu. APT installs the runtime dependencies listed in [the package metadata](release/DEBIAN/control).

```sh
chmod 755 release/usr/bin/gnome-solid-color
dpkg-deb --root-owner-group -Zxz --build release gnome-solid-color_1.1.1-1_all.deb
sudo apt install ./gnome-solid-color_1.1.1-1_all.deb
```

## Run the tests

After installing the dependencies, run the tests from the repository root. They use temporary settings, simulated portal responses and an in-memory GNOME settings backend. The rendering tests write PNG files to the working directory.

```sh
/usr/bin/python3 verifyapp.py
/usr/bin/python3 extra.py --render
```

## Settings and upgrades

The package replaces the earlier `desktop-background-color` package. Saved swatches, gradients and wallpaper settings stay in `~/.config/desktop-background-color/settings.json` unless you have set a different XDG configuration directory.

## Support

[Report an issue](https://github.com/ninoleto/gnome-solid-color/issues) · [Support Nino on Ko-fi](https://ko-fi.com/ninoleto)

Released under the [GNU General Public License](LICENSE), version 3 or later.
