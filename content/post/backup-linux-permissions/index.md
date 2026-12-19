+++
author = "Lonus"
title = "Backing Up Linux Directories While Preserving Permissions and Ownership"
date = "2026-12-18"
draft = false
description = "Use a Bash script and GNU tar to back up several Linux folders and verify owners, permissions and symlinks after restoring them."
tags = ["linux","bash","tar","rsync","wsl2"]
categories = ["Guide","Linux"]
image = "backup-linux-permissions.png"
+++
<!--adsense-->

> **TLDR:** For a single folder this is all I need. I'm using GNU tar on Linux and saving the archive outside the folder I'm backing up.

```bash
sudo tar --numeric-owner -cpf spotify.tar -C /home/lonus/Docker Spotify
mkdir restore-test
sudo tar --numeric-owner --same-owner -xpf spotify.tar -C restore-test
```

## Reason why....

In a previous post I went over [how to mount my Ubuntu drive in WSL2]({{< relref "/post/mount-ext4-to-wsl2" >}}) so I could access the files from Windows.

One of the folders I wanted to get out of that drive was the one I had under `/home/lonus/Docker/Spotify`. Now copying the folder is easy. The fun part is figuring out which user inside a container owned a particular file after you've already changed the owner of the entire folder to your user.

I'm working with a folder I can see on the drive. If Docker manages the files in a named volume and you want them on another server, you can {{< post-link "migrate-docker-volumes-ssh" "transfer the volume directly over SSH" >}}.

If I'm booted into Ubuntu I can use the path from the TLDR. From WSL I need to include the mount point. Here's how I check the files on the mounted drive before copying anything.

```bash
sudo ls -lan /mnt/wsl/PHYSICALDRIVE1p2/home/lonus/Docker/Spotify
```

The `n` is the important part here. It shows me the user and group IDs. If I have a folder owned by `1000:1000` and a file inside owned by `33:33` I want those same two owners when I extract the archive.

{{< notice warning >}}Stop anything writing to these folders first. If one of them contains a running database use the database's own backup tools. Also keep the backup somewhere private. A tar file can have all your .env files and credentials in it.{{< /notice >}}

## What happened to my temporary folder?

The first version of my script created a temporary folder, copied everything into it with `rsync` and then created the tar file. I was using `realpath --relative-to` to figure out where to put each folder.

Try running this example.

```bash
realpath -m --relative-to=/home/lonus /mnt/wsl/PHYSICALDRIVE1p2/home/lonus/Docker/Spotify
```

The result starts with `../../mnt/wsl/`. Imagine adding that to the end of `/tmp/my-backup/`. Those two `..` take you right back out of the temporary folder. Here's the path calculation from that first script using an example folder. This just prints the paths.

```bash
source=/mnt/wsl/PHYSICALDRIVE1p2/home/lonus/Docker/Spotify
relative_path=$(realpath -m --relative-to=/home/lonus "$source")
echo "/tmp/my-backup/$relative_path"
realpath -m "/tmp/my-backup/$relative_path"
```

Turns out I can tell `tar` where to start looking with `-C` and skip copying the files twice.

<!--adsense-->

## Backing up multiple folders

I saved the following as `archiver.sh`. The first argument is the name of the archive and everything after that is a file or directory I want to include. Use absolute paths for the sources.

```bash
#!/usr/bin/env bash
set -euo pipefail
umask 077

if (( $# < 2 )); then
    echo "Usage: $0 backup.tar /path/to/folder [/another/path ...]" >&2
    exit 1
fi

archive=$1
shift
sources=()
for path in "$@"; do
    if [[ $path != /* || $path == / || /$path/ == */../* ]]; then
        echo "Check the source path: $path" >&2
        exit 1
    fi
    sources+=("${path#/}")
done

set -C
sudo tar --numeric-owner --acls --xattrs -cpf - -C / -- "${sources[@]}" > "$archive"
echo "Saved $archive"
```

For example if I have the Ubuntu drive mounted in WSL I'd run it like this from a private folder on another drive.

```bash
chmod +x archiver.sh
./archiver.sh ubuntu-docker.tar \
  /mnt/wsl/PHYSICALDRIVE1p2/home/lonus/Docker/Spotify \
  /mnt/wsl/PHYSICALDRIVE1p2/home/lonus/Docker/AnotherApp
```

Replace both paths with your own and keep the archive outside **all** the folders you're adding. Run the script as your normal user. Only `tar` needs `sudo` to read the files.

### Know the script!

- `umask 077` makes the new archive private to my user on a regular Linux filesystem.
- `shift` takes the name of the archive out of the list so I can loop through the rest of the arguments.
- `sources` holds the paths without the first slash. With `-C /` the paths still point to the right files and I can extract them somewhere else.
- `--acls` and `--xattrs` include access control lists and extended attributes. I'm restoring to a Linux filesystem that supports them.
- `set -C` keeps the shell from overwriting an existing regular file. If the backup fails you might have a partial archive. Check the error and use a fresh filename when you retry.

## Extracting the backup

Before extracting anything I like to see where the files are going to end up.

```bash
tar --numeric-owner -tvf ubuntu-docker.tar
```

Notice the names start with `mnt/wsl/`. If I extract the archive in my home directory I'll end up with a folder called `mnt` there. For testing I use an empty directory.

```bash
restore=$(mktemp -d)
sudo tar --numeric-owner --same-owner --acls --xattrs -xpf ubuntu-docker.tar -C "$restore"
```

Only do this as root with an archive you trust. The `p` in `-xpf` tells tar to preserve permissions. With `--numeric-owner` the file that belonged to user 33 still belongs to user 33 even if the username is different on the new machine. Check that those IDs actually belong to the users you intended before putting the files back into use.

<!--adsense-->

## Did it keep the permissions?

With the original drive still mounted I can use `rsync` to check each folder against its restored copy without copying anything. Stay in the same terminal so `$restore` still points to the test directory. Use the same mount point and folder names you passed to `archiver.sh`.

```bash
for folder in Spotify AnotherApp; do
    original="/mnt/wsl/PHYSICALDRIVE1p2/home/lonus/Docker/$folder"
    sudo rsync -aHAXnic --numeric-ids "$original/" "${restore:?Missing restore directory}$original/" || break
done
```

The `n` makes this a dry run, `i` shows what would change and `c` compares file contents using checksums. If both checks finish successfully with no output, rsync didn't find anything from either source it needed to update.

And that's why I don't run `chown -R` on the entire backup after extracting it. I'd be undoing one of the things I went through all this trouble to keep.

<!--adsense-->
