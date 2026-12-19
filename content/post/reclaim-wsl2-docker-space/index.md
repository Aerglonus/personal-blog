+++
author = "Lonus"
title = "How to Reclaim Disk Space Used by WSL2 and Docker Desktop"
date = "2026-12-18"
draft = false
description = "How to find out which virtual disk is taking up space, clean up Docker build cache and compact a WSL2 disk on Windows."
tags = ["wsl2","docker","windows","linux"]
categories = ["Guide","Windows","Docker"]
image = "reclaim-wsl2-docker-space.png"
+++
<!--adsense-->

> **TLDR:** Run `docker system df -v` first. If you already deleted the files and Windows still shows the same amount of free space, check which virtual disk they were on before you start compacting anything.

## Where did my space go?

Let's say I have a 20 GB file in my home directory in Debian. I delete it, run `df -h /` and sure enough I have the 20 GB back. I go to **This PC**, refresh the page and my C drive is just as full as it was before.

Now if I had deleted that same file from `/mnt/c/Users` I wouldn't be writing this part of the post.

The files under `/mnt/c` are already on my Windows drive. My Debian home directory on the other hand is inside a virtual disk called `ext4.vhdx`. That file can grow as I add stuff to Debian and stay just as big when I delete it. To make things a little more interesting Docker Desktop has its own disk too.

## Which one am I looking for?

I open PowerShell as administrator with my usual Windows account and keep this window open so I can use the same paths later. First I check how much space I have left on Windows and what Docker is using.

```powershell
Get-PSDrive C | Select-Object Name, Free
wsl --list --verbose
docker system df -v
docker ps -a
docker volume ls
```

For Debian I use the [registry lookup from Microsoft](https://learn.microsoft.com/en-us/windows/wsl/disk-space#how-to-locate-the-vhdx-file-and-disk-path-for-your-linux-distribution). Change `Debian` to the name you got from the previous command.

```powershell
$distro = Get-ChildItem 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Lxss' |
    Where-Object { $_.GetValue('DistributionName') -eq 'Debian' }
$disk = Join-Path $distro.GetValue('BasePath') 'ext4.vhdx'
Get-Item -LiteralPath $disk | Select-Object FullName, Length
```

For Docker Desktop I start here.

```powershell
Get-ChildItem "$env:LOCALAPPDATA\Docker\wsl" -Recurse -Filter *.vhdx |
    Select-Object FullName, Length
```

In my older notes I had `data\ext4.vhdx` and later on `disk\docker_data.vhdx`. If you've moved Docker already, check **Settings > Resources > Advanced** for the actual location. Don't just pick the first file that ends in `.vhdx`.

For the rest of the example `$disk` points to Debian. To work on Docker's disk instead, set `$disk` to the data file you just identified. Here's an example for the default location on newer installs.

```powershell
# Only for Docker Desktop if this matches your data disk
$disk = "$env:LOCALAPPDATA\Docker\wsl\disk\docker_data.vhdx"
```

```powershell
Get-Item -LiteralPath $disk | Select-Object FullName, Length
```

If that fails, stop and check the path. Right click the file in Explorer, go to **Properties** and write down **Size on disk**. On a sparse file that number can be quite different from the length PowerShell printed.

<!--adsense-->

## Cleaning up Docker

If most of the space in `docker system df` is under **Build Cache**, this is where I'd start.

```powershell
docker builder prune --filter "until=168h"
docker system df
```

This asks before pruning eligible dangling build cache older than a week. The next time I build an image I might have to wait for Docker to run those steps again.

{{< notice warning >}}A volume can show up as unused just because the container that used it was removed. That volume might still have your entire database in it. Leave volumes alone unless you know what's inside and have a backup.{{< /notice >}}

Give Docker Desktop a chance to reclaim the space and check Windows again. If the space is taken up by images and volumes you actually use, I'd {{< post-link "move-docker-desktop-data" "move Docker Desktop's data to another drive" >}}.

## Compacting the virtual disk

If you picked Docker's disk, skip the next block and go straight to shutting down WSL. For Debian I first let Linux tell the virtual disk which blocks are free.

```powershell
wsl -d Debian -- df -h /
wsl -d Debian -u root -- fstrim -v /
```

This trims the root filesystem of **Debian**. It won't trim Docker Desktop's separate disk. The number printed by `fstrim` isn't a promise of how much space you'll get back on Windows either.

### Shutting down WSL

I run `docker compose stop` in each Compose project folder. For a standalone container I use `docker stop my-container` with its name from `docker ps`.

{{< notice warning >}}Save your work, stop your containers cleanly and quit Docker Desktop from the system tray. The next command stops ALL running WSL distributions. Make a backup of the disk you're going to compact while it's offline and keep it on a different drive.{{< /notice >}}

Back in the same PowerShell window I run the following.

```powershell
wsl --shutdown
wsl --list --running
```

Close anything that starts WSL back up, including VS Code windows connected to it. Once the list is empty, I copy the disk to my backup drive. Replace `E:\Backups` with an existing folder on a different drive with enough space. Keep Docker Desktop closed.

```powershell
$backup = Join-Path 'E:\Backups' ("{0}-{1}.vhdx" -f (Get-Item -LiteralPath $disk).BaseName, (Get-Date -Format 'yyyyMMdd-HHmmss'))
Copy-Item -LiteralPath $disk -Destination $backup -ErrorAction Stop
Get-Item -LiteralPath $disk, $backup | Select-Object FullName, Length
```

Check that the copy finished and both sizes match before continuing. The next command prints the DiskPart selection line for your **original** disk. Copy that line, then start DiskPart.

```powershell
'select vdisk file="{0}"' -f $disk
diskpart
```

At the `DISKPART>` prompt paste the line you copied, then run `detail vdisk`. Here's what that would look like for a Debian disk on D.

```text
select vdisk file="D:\WSL\Debian\ext4.vhdx"
detail vdisk
```

Check the path again. [DiskPart can compact a dynamically expanding disk](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/compact-vdisk) while it's detached. If it's in use, the type is wrong or you're unsure which disk you selected, type `exit` and stop here.

```text
compact vdisk
exit
```

The same DiskPart requirements apply if you're working on a backed up, detached Docker data disk. If Docker manages the disk and reports it as busy or unsupported, leave it alone. Don't force a detach or change the sparse flag.

## Did it work?

Check **Size on disk** again and compare the free space with the number from the beginning. Here's the check for C and my Debian installation.

```powershell
Get-PSDrive C | Select-Object Name, Free
wsl -d Debian -- df -h /
```

If your disk is on D, use `Get-PSDrive D` both times. For Docker, start Docker Desktop from the Start menu, wait for the engine to start and run `docker ps -a` and `docker volume ls`. Start the projects you stopped with `docker compose start` from each project folder and check your data.

If `df -h /` gives you the same result as it did right before compacting, that's fine. The part I wanted to change was how much space the file was taking up on **Windows**.

<!--adsense-->
