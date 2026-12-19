+++
author = "Lonus"
title = "Linux에서 권한과 소유권을 유지하며 디렉터리 백업하기"
date = "2026-12-18"
draft = false
description = "Bash 스크립트와 GNU tar로 Linux 폴더 여러 개를 백업하고 복원한 뒤 소유자, 권한, 심볼릭 링크를 확인하는 방법입니다."
tags = ["linux","bash","tar","rsync","wsl2"]
categories = ["Guide","Linux"]
image = "backup-linux-permissions.png"
+++
<!--adsense-->

> **요약** 폴더 하나만 백업하려면 아래 명령어로 충분합니다. 저는 Linux에서 GNU tar를 사용하고 백업 대상 폴더 바깥에 아카이브를 저장합니다.

```bash
sudo tar --numeric-owner -cpf spotify.tar -C /home/lonus/Docker Spotify
mkdir restore-test
sudo tar --numeric-owner --same-owner -xpf spotify.tar -C restore-test
```

## 왜 이 작업이 필요했을까?

지난 글에서는 Windows에서 Ubuntu 파일에 접근할 수 있도록 [Ubuntu가 설치된 드라이브를 WSL2에 마운트하는 방법]({{< relref "/post/mount-ext4-to-wsl2" >}})을 소개했습니다.

그 드라이브에서 꺼내 오고 싶었던 폴더 중 하나가 `/home/lonus/Docker/Spotify`였습니다. 폴더를 복사하는 건 쉽습니다. 문제는 폴더 전체의 소유자를 내 계정으로 바꿔 버린 다음에야 컨테이너 안에서 원래 어떤 사용자가 어떤 파일을 소유했는지 알아내야 할 때죠.

여기서는 드라이브에 직접 보이는 폴더를 다룹니다. Docker가 이름이 지정된 볼륨에 파일을 관리하고 있고 그 파일을 다른 서버로 옮기려는 거라면 {{< post-link "migrate-docker-volumes-ssh" "SSH로 볼륨을 바로 전송" >}}할 수도 있습니다.

Ubuntu로 부팅했다면 맨 위 요약에 있는 경로를 쓰면 됩니다. WSL에서는 마운트 지점까지 경로에 포함해야 합니다. 파일을 복사하기 전에 저는 아래 명령어로 마운트한 드라이브의 내용을 확인합니다.

```bash
sudo ls -lan /mnt/wsl/PHYSICALDRIVE1p2/home/lonus/Docker/Spotify
```

여기서 중요한 건 `n`입니다. 사용자와 그룹을 숫자 ID로 보여 주거든요. 폴더 소유자가 `1000:1000`이고 그 안에 있는 파일의 소유자가 `33:33`이라면 아카이브를 풀었을 때도 각각 그대로였으면 합니다.

{{< notice warning >}}먼저 이 폴더들에 데이터를 쓰는 프로그램을 중지하세요. 실행 중인 데이터베이스가 있다면 해당 데이터베이스의 백업 도구를 사용하세요. 백업 파일은 다른 사람이 접근할 수 없는 곳에 보관하세요. tar 파일 안에 .env 파일과 인증 정보가 전부 들어 있을 수도 있습니다.{{< /notice >}}

## 임시 폴더는 왜 없앴을까?

처음 만든 스크립트에서는 임시 폴더를 만들고 `rsync`로 파일을 전부 복사한 다음 tar 파일로 묶었습니다. 각 폴더를 어디에 넣을지는 `realpath --relative-to`로 계산했습니다.

아래 예시를 한번 실행해 보세요.

```bash
realpath -m --relative-to=/home/lonus /mnt/wsl/PHYSICALDRIVE1p2/home/lonus/Docker/Spotify
```

결과가 `../../mnt/wsl/`로 시작합니다. 이걸 `/tmp/my-backup/` 뒤에 붙이면 어떻게 될까요? `..` 두 개를 따라가면 임시 폴더 밖으로 빠져나오게 됩니다. 처음 만든 스크립트에서 경로를 계산하던 부분을 예시 폴더로 재현해 봤습니다. 아래 명령어는 경로만 출력합니다.

```bash
source=/mnt/wsl/PHYSICALDRIVE1p2/home/lonus/Docker/Spotify
relative_path=$(realpath -m --relative-to=/home/lonus "$source")
echo "/tmp/my-backup/$relative_path"
realpath -m "/tmp/my-backup/$relative_path"
```

알고 보니 `tar`에 `-C`로 시작 위치를 지정해 주면 파일을 두 번 복사할 필요가 없었습니다.

<!--adsense-->

## 폴더 여러 개 백업하기

아래 내용을 `archiver.sh`로 저장했습니다. 첫 번째 인수는 아카이브 이름이고 그 뒤에는 백업에 포함할 파일이나 디렉터리를 나열합니다. 원본 경로는 절대 경로로 입력하세요.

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

예를 들어 Ubuntu 드라이브를 WSL에 마운트했다면 다른 드라이브에서 제 계정만 접근할 수 있는 폴더를 열고 이렇게 실행합니다.

```bash
chmod +x archiver.sh
./archiver.sh ubuntu-docker.tar \
  /mnt/wsl/PHYSICALDRIVE1p2/home/lonus/Docker/Spotify \
  /mnt/wsl/PHYSICALDRIVE1p2/home/lonus/Docker/AnotherApp
```

두 경로 모두 본인 환경에 맞게 바꾸세요. 아카이브는 백업 대상에 포함된 **모든 폴더의 바깥**에 저장합니다. 스크립트는 평소 쓰는 계정으로 실행하세요. 파일을 읽을 때 `tar`에만 `sudo`가 필요합니다.

### 스크립트 뜯어보기

- `umask 077`을 설정하면 일반적인 Linux 파일 시스템에서 새 아카이브에 제 계정만 접근할 수 있습니다.
- `shift`는 인수 목록에서 아카이브 이름을 빼 줍니다. 그다음 나머지 인수를 하나씩 처리합니다.
- `sources`에는 맨 앞의 슬래시를 뺀 경로를 저장합니다. `-C /`로 시작 위치를 지정하면 올바른 파일을 찾을 수 있고 나중에 다른 위치에 풀 수도 있습니다.
- `--acls`와 `--xattrs`는 접근 제어 목록과 확장 속성을 포함합니다. 저는 두 기능을 지원하는 Linux 파일 시스템에 복원합니다.
- `set -C`는 셸이 기존 일반 파일을 덮어쓰지 못하게 합니다. 백업에 실패하면 불완전한 아카이브가 남을 수 있으니 오류를 확인하고 다시 시도할 때는 새 파일 이름을 쓰세요.

## 백업 풀기

저는 아카이브를 풀기 전에 파일들이 어디에 들어갈지부터 확인합니다.

```bash
tar --numeric-owner -tvf ubuntu-docker.tar
```

이름이 `mnt/wsl/`로 시작하는 게 보이시나요? 홈 디렉터리에서 그대로 풀면 그 안에 `mnt` 폴더가 생깁니다. 테스트할 때는 빈 디렉터리를 사용합니다.

```bash
restore=$(mktemp -d)
sudo tar --numeric-owner --same-owner --acls --xattrs -xpf ubuntu-docker.tar -C "$restore"
```

출처를 신뢰할 수 있는 아카이브만 root 권한으로 푸세요. `-xpf`의 `p`는 권한을 유지하라는 뜻입니다. `--numeric-owner`를 사용하면 새 컴퓨터에서 사용자 이름이 다르더라도 33번 사용자 소유였던 파일은 여전히 33번 사용자 소유입니다. 파일을 다시 사용하기 전에 해당 ID가 의도한 사용자에게 할당돼 있는지 확인하세요.

<!--adsense-->

## 권한이 그대로 남아 있을까?

원본 드라이브가 아직 마운트된 상태라면 `rsync`로 파일을 복사하지 않고도 각 폴더를 복원본과 비교할 수 있습니다. `$restore`가 테스트 디렉터리를 계속 가리키도록 같은 터미널에서 진행하세요. 마운트 지점과 폴더 이름은 `archiver.sh`에 전달한 것과 동일하게 맞춥니다.

```bash
for folder in Spotify AnotherApp; do
    original="/mnt/wsl/PHYSICALDRIVE1p2/home/lonus/Docker/$folder"
    sudo rsync -aHAXnic --numeric-ids "$original/" "${restore:?Missing restore directory}$original/" || break
done
```

`n`은 실제 복사 없이 시뮬레이션만 하고, `i`는 달라질 항목을 보여 주고, `c`는 체크섬으로 파일 내용을 비교합니다. 두 검사 모두 아무 출력 없이 정상적으로 끝났다면 rsync가 두 원본에서 복원본에 반영할 차이를 찾지 못한 겁니다.

아카이브를 풀고 나서 제가 백업 전체에 `chown -R`을 실행하지 않는 이유가 바로 이겁니다. 애써 유지한 소유권을 제 손으로 다시 바꾸는 셈이니까요.

<!--adsense-->
