+++
author = "Lonus"
title = "SSH로 Docker 볼륨을 다른 호스트로 옮기는 방법"
date = "2026-12-18"
draft = false
description = "양쪽 호스트에 tar 파일을 따로 저장하지 않고 SSH로 Docker 볼륨을 다른 Linux 호스트에 복사하는 방법입니다."
tags = ["docker","ssh","linux","tar"]
categories = ["Guide","Docker","Linux"]
image = "migrate-docker-volumes-ssh.png"
+++
<!--adsense-->

> **요약** 원본 볼륨에 데이터를 쓰는 프로그램을 모두 중지하고 다른 호스트에 빈 볼륨을 만든 다음, 원본 호스트의 Bash에서 아래 명령어를 실행하세요.

```bash
set -o pipefail
docker run --rm -v blog_content:/from:ro alpine:3.22 tar -C /from -cf - . |
  ssh -T lonus@new-server 'docker run --rm -i -v blog_copy:/to alpine:3.22 tar --numeric-owner -C /to -xpf -'
```

## tar 파일은 어디에 저장될까?

보통 다른 컴퓨터로 폴더를 옮길 때는 압축한 다음 `scp`로 복사하고 옮긴 곳에서 압축을 풉니다. 그런데 옮기려는 Docker 볼륨은 50GB이고 아카이브를 만들 드라이브에는 10GB밖에 남아 있지 않다면 어떨까요?

이 명령어가 마음에 드는 이유는 제 컴퓨터에서 `tar`가 파일을 읽기 시작하면 다른 쪽에서도 바로 풀기 시작할 수 있다는 겁니다. 아카이브를 잠깐 저장하려고 50GB를 더 확보할 필요가 없어요.

이 예시에서는 Linux 호스트 두 대와 Bash, 일반적인 [이름이 지정된 Docker 볼륨](https://docs.docker.com/engine/storage/volumes/#back-up-restore-or-migrate-data-volumes)을 사용합니다. Docker 연동을 켰다면 보내는 쪽은 WSL에서도 실행할 수 있어요. 양쪽 사용자 모두 Docker를 실행할 권한이 있어야 하고, 원격 호스트에서는 Docker를 실행할 때 별도로 암호를 입력할 필요가 없어야 합니다.

## 실제 볼륨 이름 확인하기

Compose 파일이 있는 폴더에서 아래 명령어를 실행합니다. `blog`를 본인의 서비스 이름으로 바꾸세요.

```bash
docker inspect "$(docker compose ps -q blog)" \
  --format '{{range .Mounts}}{{println .Type .Name .Destination}}{{end}}'
```

예를 들어 이런 결과가 나올 수 있습니다.

```text
volume blog_content /var/lib/ghost/content
```

Compose 파일에서 볼륨 이름을 `content`로 지정했다면 그대로 쓰고 싶을 텐데요. 제 경우에는 Docker Compose가 앞에 프로젝트 이름을 붙였습니다.

{{< notice warning >}}복사 전에 `docker volume inspect blog_content`로 원본을 확인하세요. 이름을 잘못 입력하면 Docker가 빈 볼륨을 새로 만드는 바람에 아무것도 복사하지 않고도 작업이 성공할 수 있습니다. 유형이 bind라면 호스트에 있는 폴더를 보고 있는 겁니다.{{< /notice >}}

바인드 마운트라면 저는 {{< post-link "backup-linux-permissions" "Linux 폴더를 권한과 소유권까지 함께 백업" >}}합니다. 아래에서는 `blog_content`라는 볼륨을 기준으로 진행합니다.

### 받는 쪽 호스트 준비하기

```bash
docker volume inspect blog_content
docker pull alpine:3.22
ssh lonus@new-server 'docker info --format "{{.Name}}" && docker volume ls'
ssh lonus@new-server 'docker pull alpine:3.22'
```

처음 연결할 때는 SSH 호스트 키의 지문을 확인하세요. 일반적인 Linux용 Docker 설치 환경에서는 아래 명령어로 새 서버의 여유 공간을 확인합니다.

```bash
ssh lonus@new-server 'df -h "$(docker info --format "{{.DockerRootDir}}")"'
```

`blog_copy`가 이미 있다면 다른 이름을 정하고 아래 명령어에서도 모두 그 이름으로 바꾸세요. `docker volume create`를 다시 실행해도 기존 볼륨이 비워지지는 않습니다.

```bash
ssh lonus@new-server 'docker volume create blog_copy'
```

새 서버의 애플리케이션은 아직 시작하지 않습니다. 원본 서버에서 Compose 프로젝트 폴더로 가서 프로젝트를 중지한 다음 같은 볼륨을 쓰는 다른 컨테이너가 실행 중인지 확인합니다.

```bash
docker compose stop
docker ps --filter volume=blog_content
```

볼륨에 데이터를 쓰는 작업이 모두 끝날 때까지 기다리세요. 데이터베이스를 옮긴다면 해당 데이터베이스의 백업 및 복원 도구를 사용하세요. 이 Ghost 예시에서는 콘텐츠 폴더만 복사하고 있습니다. [Ghost와 Cloudflare 설치 가이드]({{< relref "/post/ghost-and-cloudflare" >}})에서 설정한 MySQL 데이터베이스 기억하시나요? 글은 거기에 저장되기 때문에 따로 옮겨야 합니다.

<!--adsense-->

## 명령어 뜯어보기

맨 위의 전송 명령어에 종료 상태를 확인하는 줄을 추가했습니다. 원본 호스트에서 실행하세요. 마지막 줄의 출력이 `0`이 아니라면 여기서 멈추고 양쪽의 오류 메시지를 확인합니다.

```bash
set -o pipefail
docker run --rm -v blog_content:/from:ro alpine:3.22 tar -C /from -cf - . |
  ssh -T lonus@new-server 'docker run --rm -i -v blog_copy:/to alpine:3.22 tar --numeric-owner -C /to -xpf -'
echo $?
```

- `/from:ro` 덕분에 첫 번째 컨테이너는 볼륨을 읽을 수만 있고 내용을 변경할 수는 없습니다.
- `tar -C /from -cf - .`은 해당 폴더로 이동해 숨김 파일까지 모두 묶습니다. `f` 뒤의 하이픈은 아카이브를 표준 출력으로 보냅니다.
- `ssh -T`는 터미널을 할당하지 않고 그 데이터를 두 번째 컴퓨터로 전달합니다.
- `docker run -i`는 받는 컨테이너의 표준 입력을 열어 둡니다. 평소 `-it`를 쓸 때처럼 `t`까지 붙이지 마세요.
- `tar --numeric-owner -C /to -xpf -`는 표준 입력으로 아카이브를 받아 원래 권한과 숫자 형식의 사용자 및 그룹 ID를 적용해 새 볼륨에 풉니다.

전송 중에 연결이 끊기면 이미 풀린 파일은 그대로 남습니다. 저는 이럴 때 새 빈 볼륨을 만들고 처음부터 다시 시작합니다. 이 명령어에는 이어받기나 기존 파일을 정리하는 기능이 없습니다.

## 복사한 파일 확인하기

애플리케이션을 시작하기 전에 일반 파일의 체크섬을 비교합니다. 두 목록이 같은 폴더에 저장되도록 원본 컴퓨터에서 두 명령어를 모두 실행합니다.

```bash
docker run --rm -v blog_content:/data:ro alpine:3.22 \
  sh -c 'cd /data && find . -type f -exec sha256sum {} +' > source.sha256
ssh -T lonus@new-server \
  'docker run --rm -v blog_copy:/data:ro alpine:3.22 sh -c "cd /data && find . -type f -exec sha256sum {} +"' > destination.sha256

wc -l source.sha256 destination.sha256
diff -u <(LC_ALL=C sort source.sha256) <(LC_ALL=C sort destination.sha256)
```

두 명령어가 모두 성공했는지, 파일 수가 예상과 맞는지 확인하세요. 목록이 둘 다 비어 있어도 `diff`에는 아무것도 나오지 않습니다. 이 방법으로는 파일 내용을 비교할 수 있어요. 애플리케이션이 데이터를 쓰는 디렉터리의 소유자와 권한도 확인하는 게 좋습니다. 저는 아래 명령어로 두 볼륨의 최상위 디렉터리를 숨김 파일과 사용자 및 그룹 ID까지 포함해 비교합니다.

```bash
docker run --rm -v blog_content:/data:ro alpine:3.22 ls -lan /data
ssh -T lonus@new-server 'docker run --rm -v blog_copy:/data:ro alpine:3.22 ls -lan /data'
```

## Compose에서 새 볼륨 사용하기

제 Compose 파일에서 볼륨을 사용하는 부분입니다. 서비스에서는 여전히 `content`를 쓰고 최상위 `volumes` 항목에서 새 호스트의 어떤 볼륨을 연결할지 지정합니다.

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

이렇게 하면 이름을 잘못 적었을 때 Compose가 빈 볼륨을 새로 만드는 대신 오류를 알려 줍니다. 나머지 프로젝트와 데이터베이스가 준비되면 새 서버에서 `docker compose up -d`를 실행합니다. 예전에 올린 이미지가 열리는지, 새 이미지도 올릴 수 있는지 확인합니다. 제대로 옮겨졌다는 확신이 들 때까지 원본 볼륨과 별도 백업은 보관해 둡니다.

<!--adsense-->
