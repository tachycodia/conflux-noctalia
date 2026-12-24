# Conflux folders for Noctalia

When Noctalia changes your palette, this add-on recolours the default blue [Conflux](https://github.com/MoshiurRahmanAdib/Conflux-Icon-Theme) folder icons. The gradients and folder symbols stay in place. Explicit colour choices such as `folder-green` keep their original colours.

The add-on builds a separate **Conflux-Noctalia** theme. It links to the original icons for apps, file types and other artwork. Run `update-conflux` whenever you want the latest upstream icons.

> [!WARNING]
> OpenAI Codex, generated the code, tests and documentation. I personally double checked everything. Review [the script](update-conflux) before running it. It installs a Noctalia hook and replaces the generated theme directory on each rebuild. Keep personal files out of that directory.

![Conflux folders rendered in violet, teal and gold with Noctalia](preview.png)

## Install

Use a Linux desktop running Noctalia with user templates, Python 3.9+, Git and `gtk-update-icon-cache`. No Python packages or administrator privileges are needed. GSettings is optional.

1. In Noctalia, disable any other template that selects an icon theme. In particular, **Papirus Icon Theme** (`papirus-icons`) can switch you back to Papirus when the palette changes.
2. Clone this repository or [download and extract the ZIP](https://github.com/tachycodia/conflux-noctalia/archive/refs/heads/main.zip). Open a terminal in the directory containing this README and run the following commands. The last command reapplies all enabled Noctalia templates.

   ```sh
   python3 update-conflux --install
   noctalia msg config-reload
   noctalia msg templates-apply
   ```

3. Select **Conflux-Noctalia** in the settings your apps use. The plain **Conflux** theme keeps the original folder colours.

   - **GTK apps and Luciole on niri** — Open [nwg-look](https://github.com/nwg-piotr/nwg-look), choose **Icon theme**, select **Conflux-Noctalia** and click **Apply**. This also updates apps that read the icon theme from GSettings. You only need to select it once. Noctalia handles future palette changes.
   - **Qt apps** — If you use **qt6ct** or **qt5ct**, select **Conflux-Noctalia** under **Icon Theme** and click **Apply**. On KDE Plasma, use **System Settings → Icons**.

   If you prefer the terminal, this command sets the same GSettings preference as nwg-look.

   ```sh
   gsettings set org.gnome.desktop.interface icon-theme Conflux-Noctalia
   ```

   If your session uses configuration files directly, set `gtk-icon-theme-name=Conflux-Noctalia` under `[Settings]` in `~/.config/gtk-3.0/settings.ini` for GTK 3, or `Net/IconThemeName "Conflux-Noctalia"` in your xsettingsd configuration.

4. Switch to a wallpaper with a different palette or pick another Noctalia colour scheme. The folders should follow. Reopen any apps that cache the old icons.

## Update

```sh
update-conflux
```

This runs `git pull --ff-only` in the Conflux checkout, regenerates the folder icons with the current palette, and rebuilds and validates the icon cache. It updates the icon pack only. To rebuild without contacting GitHub, run `update-conflux --apply`. If your shell cannot find the command, use `~/.local/bin/update-conflux`.

## What gets installed

| Default location | Purpose |
| --- | --- |
| `~/.local/share/icons/Conflux/` | Existing Git checkout or a new shallow clone from upstream |
| `~/.local/share/icons/Conflux-Noctalia/` | Generated files, rebuilt on each palette change. Keep custom files elsewhere. |
| `~/.local/bin/update-conflux` | Installer, updater and palette hook in one Python script |
| `~/.config/noctalia/conflux-noctalia.toml` and `.in` | Noctalia user template and its three colour tokens |
| `~/.cache/noctalia/conflux-noctalia.palette` | Source, primary and surface colours from Noctalia |

The script respects XDG data, config and cache locations. It uses the standard Noctalia config directory. It leaves desktop preferences and other templates under your control. If a different command or unmanaged theme already occupies an installation path, the installer stops.

## How it works

Noctalia runs `update-conflux --apply` after rendering the palette. The script starts from the upstream SVGs each time, uses the source colour for the folder face, and blends lighter and darker stops for the gradient. It adjusts very light or dark colours and uses the primary colour when the source is close to the background. Aliases such as Pictures follow their recoloured targets.

The script builds the theme in a temporary directory, checks key folder designs and validates the cache before replacing the generated directory. If GSettings already selects Conflux-Noctalia, the script briefly switches to Conflux and back to refresh apps that listen for theme changes.

## Troubleshooting

- **No palette yet** — Check `noctalia config validate` and `noctalia theme --list-templates` for `conflux_folders`. Run `noctalia msg templates-apply` in your desktop session.
- **The theme is missing in nwg-look** — Run `noctalia msg templates-apply`, then close and reopen nwg-look to refresh the list.
- **Folders switch back to Papirus** — Disable the Papirus template and select Conflux-Noctalia again.
- **Git cannot fast-forward** — Inspect your Conflux checkout for local changes or divergent history. The updater does not force a reset.
- **Unsupported folder colours** — The script recognises specific SVG colours in `places/scalable`. An upstream redesign may require a new mapping. If generation fails, the previous generated directory stays in place. The Git checkout may already have advanced, so icons linked directly to it can still change.

## Uninstall

Select a different theme first, for example `Conflux`, in each place where you enabled the generated theme. Then run the following commands.

```sh
~/.local/bin/update-conflux --uninstall
noctalia msg config-reload
```

This removes the generated theme, command, template and palette. It keeps the original Conflux checkout and a small cache lock file. Re-enable your previous icon template if desired.

## Verification and credits

Tested with Noctalia 5.8.0 and [Conflux 41ea35a](https://github.com/MoshiurRahmanAdib/Conflux-Icon-Theme/tree/41ea35a22ce0f8746fcf12dbb7328ae395eeb110) on CachyOS with niri. That revision yielded 60 recoloured SVG designs, plus their aliases. GTK 3, GTK 4 and Qt 6 loaded sample icons. Different desktop environments may handle refreshes differently.

Run `python3 test.py ~/.local/share/icons/Conflux` from the extracted directory to exercise the installer, palette changes, updates, failure handling and removal in a temporary home with a local Git remote.

This independent integration uses [Noctalia user templates](https://docs.noctalia.dev/noctalia/theming/app-theming/). The preview shows recoloured Conflux icons from the revision linked above. The installer downloads the full theme separately if needed. See [Conflux's credits](https://github.com/MoshiurRahmanAdib/Conflux-Icon-Theme/blob/main/CREDITS.md) and [upstream licence](https://github.com/MoshiurRahmanAdib/Conflux-Icon-Theme/blob/main/LICENSE).
