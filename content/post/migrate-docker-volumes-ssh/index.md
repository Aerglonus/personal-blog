+++
author = "Lonus"
title = "How to Migrate Docker Volumes Between Hosts Using SSH"
date = "2026-12-18"
draft = false
description = "Copy a named Docker volume to another Linux host over SSH without saving a tar file on either machine."
tags = ["docker","ssh","linux","tar"]
categories = ["Guide","Docker","Linux"]
image = "migrate-docker-volumes-ssh.png"
+++
<!--adsense-->

> **TLDR:** Once you've stopped everything writing to the source volume and created an empty volume on the other host, run this from Bash on the source machine.

```bash
set -o pipefail
docker run --rm -v blog_content:/from:ro alpine:3.22 tar -C /from -cf - . |
  ssh -T lonus@new-server 'docker run --rm -i -v blog_copy:/to alpine:3.22 tar --numeric-owner -C /to -xpf -'
```

## Where's the tar file?

Usually if I want to move a folder from one machine to another I'd compress it, copy it over using `scp` and extract it on the other end. Now let's say the folder is a 50 GB Docker volume and I have 10 GB left on the drive where I'm going to create the backup.

What I like about this command is that as soon as `tar` starts reading the files on my machine the other one can start extracting them. I don't have to find another 50 GB just to hold the archive.

For this example I'm using two Linux hosts, Bash and a regular [Docker named volume](https://docs.docker.com/engine/storage/volumes/#back-up-restore-or-migrate-data-volumes). You can run the sending side from WSL if you have Docker integration enabled. Both users need to be able to run Docker and the remote one needs to do it without an interactive password prompt for Docker.

## Getting the actual volume name

From the folder where I have my Compose file I run the following. Replace `blog` with your service name.

```bash
docker inspect "$(docker compose ps -q blog)" \
  --format '{{range .Mounts}}{{println .Type .Name .Destination}}{{end}}'
```

For example I might get something like this.

```text
volume blog_content /var/lib/ghost/content
```

If you called the volume `content` in the Compose file you might have been tempted to use that name. Docker Compose added the project name in front of mine.

{{< notice warning >}}Check the source with `docker volume inspect blog_content` before running the copy. If you misspell the name, Docker can create an empty volume and you'll end up successfully copying absolutely nothing. If the type says bind you're looking at a folder on the host instead.{{< /notice >}}

For a bind mount I'd {{< post-link "backup-linux-permissions" "back up the Linux folder along with its permissions and ownership" >}}. The rest of this example is for the volume named `blog_content`.

### Getting the other host ready

```bash
docker volume inspect blog_content
docker pull alpine:3.22
ssh lonus@new-server 'docker info --format "{{.Name}}" && docker volume ls'
ssh lonus@new-server 'docker pull alpine:3.22'
```

Check the SSH host fingerprint on your first connection. On a standard Linux Docker installation I check the free space on the new server like this.

```bash
ssh lonus@new-server 'df -h "$(docker info --format "{{.DockerRootDir}}")"'
```

If `blog_copy` already exists pick a different name everywhere below. Running `docker volume create` again won't empty it.

```bash
ssh lonus@new-server 'docker volume create blog_copy'
```

I keep the new application stopped. In the original Compose folder I stop the project and check for any other running containers using that volume.

```bash
docker compose stop
docker ps --filter volume=blog_content
```

Wait until there are no writers. If you're moving a database use its backup and restore tools. In the Ghost example I'm copying the content folder. Remember the MySQL database from my [Ghost and Cloudflare guide]({{< relref "/post/ghost-and-cloudflare" >}})? That's where the posts are stored, so I still need to migrate that separately.

<!--adsense-->

## Know the command!

Here's the transfer again with the exit status check. Run this on the original host. If the last line prints anything other than `0`, stop and check the errors on both ends.

```bash
set -o pipefail
docker run --rm -v blog_content:/from:ro alpine:3.22 tar -C /from -cf - . |
  ssh -T lonus@new-server 'docker run --rm -i -v blog_copy:/to alpine:3.22 tar --numeric-owner -C /to -xpf -'
echo $?
```

- `/from:ro` lets the first container read the volume without writing to it.
- `tar -C /from -cf - .` changes into the folder and archives everything in it including hidden files. The dash after `f` sends the archive to standard output.
- `ssh -T` carries that stream to the second machine without allocating a terminal.
- `docker run -i` keeps the input open for the receiving container. Don't add the `t` you normally use with `-it`.
- `tar --numeric-owner -C /to -xpf -` reads the archive from standard input and extracts it into the new volume using the numeric user and group IDs and the original permissions.

If the connection drops halfway through, whatever got extracted is still there. I'd start again with a fresh empty volume. This command doesn't resume a transfer or delete old files.

## Checking the copy

Before starting anything I compare the checksums of the regular files. I run both commands from the original machine so the two lists end up in the same folder.

```bash
docker run --rm -v blog_content:/data:ro alpine:3.22 \
  sh -c 'cd /data && find . -type f -exec sha256sum {} +' > source.sha256
ssh -T lonus@new-server \
  'docker run --rm -v blog_copy:/data:ro alpine:3.22 sh -c "cd /data && find . -type f -exec sha256sum {} +"' > destination.sha256

wc -l source.sha256 destination.sha256
diff -u <(LC_ALL=C sort source.sha256) <(LC_ALL=C sort destination.sha256)
```

Check that both commands succeeded and that the number of files makes sense. Two empty lists also give you an empty `diff`. This checks file contents. I'd still check the owner and permissions of the directories the application writes to. Here's how I compare the top level of both volumes, including hidden files and numeric user and group IDs.

```bash
docker run --rm -v blog_content:/data:ro alpine:3.22 ls -lan /data
ssh -T lonus@new-server 'docker run --rm -v blog_copy:/data:ro alpine:3.22 ls -lan /data'
```

## Using the new volume in Compose

Here's the part of my Compose file that uses the volume. The service still uses `content` and the top level `volumes` section tells Compose which existing volume to use on the new host.

```yaml
services:
  blog:
    # Keep the image and other settings from your existing service.
    volumes:
      - content:/var/lib/ghost/content

volumes:
  content:
    external: true
    name: blog_copy
```

That way if I got the name wrong Compose will complain instead of creating an empty volume. Once the rest of the project and database are ready I run `docker compose up -d` on the new server and check that I can open an old image and upload a new one. I keep the old volume and a separate backup until I'm happy with the result.

<!--adsense-->
