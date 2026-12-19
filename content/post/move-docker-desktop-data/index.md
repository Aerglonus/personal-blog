+++
author = "Lonus"
title = "How to Move Docker Desktop Data to Another Drive on Windows"
date = "2026-12-18"
draft = false
description = "Move Docker Desktop’s WSL2 data disk from C to D and check that the same containers, images and volumes are still there."
tags = ["docker","windows","wsl2"]
categories = ["Guide","Windows","Docker"]
image = "move-docker-desktop-data.png"
+++
<!--adsense-->

> **TLDR:** In Docker Desktop go to **Settings > Resources > Advanced > Disk image location**, pick an empty folder on the other drive and apply the changes. Back up your data first and give Docker time to finish moving it.

## Reason why....

I had my `compose.yaml`, my Dockerfiles and the entire project on D. So why was I losing space on C every time I built an image?

Turns out Docker Desktop was storing its data in this file on my machine.

```text
%LOCALAPPDATA%\Docker\wsl\disk\docker_data.vhdx
```

My first idea was to move the file to D using PowerShell and then create a symbolic link so Docker could keep looking for it in the same place. Here are the two commands I had saved in my notes. See if you can spot the problem.

{{< notice warning >}}Don't run these commands. I've commented them out because the paths don't match. The steps to move the disk using Docker Desktop are further down.{{< /notice >}}

```powershell
# PowerShell
# Move-Item "$env:LOCALAPPDATA\Docker\wsl\disk\docker_data.vhdx" "D:\DockerData\docker_data.vhdx"
```

```bat
REM Command Prompt
REM mklink /D "%LOCALAPPDATA%\Docker\wsl\disk" "D:\WSL\Docker\disk"
```

I was going to put `docker_data.vhdx` in **`D:\DockerData`** and then tell Docker to look for it in **`D:\WSL\Docker\disk`**. I could've spent a good while trying to figure out where all my containers went.

And after all that, [Docker Desktop already had a setting to move the disk for me](https://docs.docker.com/desktop/features/wsl/).

## What's actually getting moved?

Take this part of a Compose file for example.

```yaml
services:
  blog:
    image: ghost:5
    volumes:
      - blog_data:/var/lib/ghost/content
      - ./themes:/var/lib/ghost/content/themes

volumes:
  blog_data:
```

- `blog_data` is a named volume. With the default local driver its files live inside Docker's data disk.
- `./themes` is a folder next to my Compose file. If that folder is on C it'll still be on C when I'm done.

If I only wanted to move the themes I'd be wasting my time moving the entire disk. Also, if the project is under `/home` in Debian, moving Docker won't move my Debian installation.

If you're keeping everything on C and just want the space back after deleting files, try {{< post-link "reclaim-wsl2-docker-space" "reclaiming the space used by WSL2 and Docker Desktop" >}} first. If you're moving the blog to a different server, you can {{< post-link "migrate-docker-volumes-ssh" "copy just the named volume over SSH" >}}.

<!--adsense-->

## Before moving anything

I'm using Docker Desktop on Windows with Linux containers and the WSL2 engine. In PowerShell I run the following commands while Docker is still up.

```powershell
docker context show
docker ps -a --format 'table {{.Names}}\t{{.Status}}'
docker image ls
docker volume ls
Get-PSDrive C,D | Select-Object Name, Free
```

Make sure you're looking at your local Docker Desktop engine. I like to keep this terminal open so I can scroll back up and compare the names afterwards. I'd also pick something I can check from the application itself, for example the last post I wrote in Ghost and an image I uploaded to it.

Check the current **Disk image location** in Docker Desktop. If you're using the default location you can look for the disk with the following command.

```powershell
Get-ChildItem "$env:LOCALAPPDATA\Docker\wsl" -Filter *.vhdx -Recurse |
    Select-Object FullName, Length
```

Make sure you have enough room on the destination for the disk and some space left over for it to grow. I'm using an empty folder called `D:\DockerData` on an internal drive.

### Making a backup

Save your Compose files, any bind mounted folders and a dump of your databases. Stop the applications cleanly. For a Compose project run `docker compose stop` from the folder where you have the Compose file. Repeat for the other projects.

For a [backup of the whole Docker Desktop disk](https://docs.docker.com/desktop/settings-and-maintenance/backup-and-restore/), quit Docker Desktop completely from the tray, save any open WSL work and run `wsl --shutdown`. Copy the data disk to a separate backup location while Docker is stopped. Keep that copy outside the folder you're about to select.

## Moving the disk

1. Start Docker Desktop again and click the gear icon.
2. Under **Resources** open **Advanced**. Take a screenshot of the current location so you have it handy.
3. Next to **Disk image location** click **Browse** and select `D:\DockerData`.
4. Apply the changes and let Docker Desktop finish the move and restart. Keep the computer awake until it's done.

{{< notice warning >}}If Docker asks you whether to use or replace an existing disk, cancel and check the folder. If you're following this example the destination should be empty.{{< /notice >}}

If you don't see the setting check that you're using Linux containers and the WSL2 backend under **General**. Check your Docker Desktop version before trying an old guide that tells you to unregister `docker-desktop-data`. Some installations don't even have that distribution.

<!--adsense-->

## Where did my containers go?

First I go back to **Resources > Advanced** and check the new path. Then in the same PowerShell window I run the following.

```powershell
Get-ChildItem 'D:\DockerData' -Recurse -Filter *.vhdx
docker context show
docker ps -a
docker image ls
docker volume ls
```

The `-a` is important. If I stopped my containers before moving the disk and just typed `docker ps` I could be staring at an empty list even though everything moved just fine.

Once the names match, run `docker compose start` in each project you stopped and check the actual data. In the Ghost example I'd open that last post and make sure the image loads too.

If the volumes are missing, check the context and disk location before running `docker compose up`. Otherwise you might end up with a brand new empty volume with exactly the name you were looking for. Keep the backup and any old disk intact until you've verified the move. If you need to recover the original disk, fully quit Docker Desktop and follow the restore instructions in the backup guide above.

<!--adsense-->
