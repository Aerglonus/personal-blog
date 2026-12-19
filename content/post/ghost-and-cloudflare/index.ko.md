+++
author = "Lonus"
title = "Cloudflare Argo Tunnel로 Ghost 블로그 설치하고 호스팅하기"
slug = "how-to-install-host-ghost-with-cloudflare-argo-tunnel"
date = "2022-06-15"
description = "Ubuntu에 Ghost를 설치하고 NGINX와 Cloudflare Argo Tunnel을 연결해 공인 IP 없이 블로그를 운영한 과정을 정리했습니다."
tags = [
    "guide",
    "self-hosted",
    "linux",
    "cms",
]
categories = [
    "Guide",
    "Self-hosting",
    "Ghost",
    "Cloudflare",
    "Linux",
]
series = ["Ghost"]
aliases = ["migrate-from-ghost"]
image = "cloudflared-ghost.png"
+++

<!--adsense-->

# 시작하기 전에 {#overview}

이 글을 찾아오셨다면 아마 저와 비슷한 상황일 겁니다.

- 집에서 직접 사이트를 운영하고 싶은데 공인 IP가 없고, 통신사에 추가 비용을 내기도 부담스럽다면요.

# 준비물 {#requirements}

- Node.js 16.x

- NGINX

- Ubuntu 20.04

- MySQL

- Cloudflare 계정

- 도메인 이름

- cloudflared 터널 서비스

- Ghost

- Certbot

> **참고** 이 글은 2022년에 제가 사용한 환경을 기준으로 썼습니다. 오래된 컴퓨터에서는 오류가 나거나 프로그램이 갑자기 종료될 수 있습니다. 제가 겪은 문제 하나는 글 마지막에 정리해 뒀습니다.

## 가장 먼저 할 일 {#first-thing}

```bash
sudo apt update
sudo apt upgrade
```

## NGINX 설치하기 {#installing-nginx}

```bash
sudo apt install nginx
```

설치가 끝나도 `NGINX`가 자동으로 시작되지 않을 때가 있습니다. 실행 상태를 확인하고 멈춰 있다면 시작합니다.

```bash
# 실행 상태 확인
sudo systemctl status nginx

# 실행 중이 아니라면 다음 명령어로 시작
sudo systemctl start nginx
```
<!--adsense-->
## Node.js 설치하기 {#installing-nodejs}

당시 Ubuntu에서 `sudo apt-get install nodejs`만 실행하면 Ghost가 지원하는 버전이 설치되지 않았습니다. 그래서 먼저 아래와 같이 저장소를 설정했습니다.

```bash
curl -sL https://deb.nodesource.com/setup_16.x | sudo -E bash
sudo apt install -y nodejs
```

`nvm`을 사용해 설치하는 방법도 있습니다.

`nvm`이 없다면 먼저 설치하세요.

```bash
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.1/install.sh | bash
```

설치가 끝나면 다음 명령어로 Node.js를 설치할 수 있습니다.

```bash
nvm install --lts # LTS 버전 설치
# 설치한 버전으로 자동 전환됩니다.
# 설치된 버전 목록을 확인하려면 아래 명령어를 실행하세요.
nvm ls
# 설치된 버전 목록과 함께
# 현재 사용 중인 버전이 표시됩니다.
```

이 글을 읽을 때 Node.js의 `LTS` 버전이나 Ghost가 지원하는 버전이 달라졌다면 아래처럼 원하는 버전을 직접 선택할 수 있습니다.

```bash
nvm ls-remote # 설치 가능한 Node.js 버전 목록
# Ghost에서 지원하는 버전을 선택하세요.
nvm install v16.5.1 # 원하는 버전으로 바꾸세요.
# 설치한 버전으로 전환
nvm use v16.5.1 # 방금 설치한 버전을 입력하세요.
```
<!--adsense-->
## MySQL 설치하기 {#installing-mysql}

다음 명령어를 실행합니다.

```bash
sudo apt install mysql-server
```

### Ghost 설치에 사용할 MySQL 사용자 설정하기 {#set-up-mysql-user-that-ghost-is-going-to-use}

MySQL에 접속합니다.

```bash
sudo mysql -u root -p
# root 비밀번호를 입력하라는 메시지가 나옵니다.
```

아래 명령어로 사용자 설정을 변경합니다. `password`는 본인이 사용할 안전한 비밀번호로 바꾸세요. **비밀번호 양쪽의 작은따옴표는 그대로 두세요.**

```sql
ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY 'password';
```

다음과 같은 결과가 나오면 됩니다.

```sql
Query OK, 0 rows affected (0.18 sec)
```

사용자와 비밀번호 설정을 마쳤으니 MySQL에서 나옵니다.

```sql
quit or \q
```
<!--adsense-->
# Ghost-CLI 설치 및 Ghost 폴더 준비하기 {#installing-ghost-cli-and-setting-ghost-folder}

Ghost-CLI는 아래 명령어로 설치합니다.

```bash
sudo npm install ghost-cli@latest --location=global
```

이제 Ghost 사이트를 설치할 위치를 정해 볼게요.

`/var/www` 아래에 폴더를 만듭니다. 다른 곳에 설치해도 되지만 저는 NGINX 설정에 맞춰 이 경로를 사용했습니다.

```bash
sudo mkdir -p /var/www/your-site-name
```

사용 중인 계정이 폴더에 접근할 수 있도록 소유자와 권한을 설정합니다.

```bash
sudo chown $USER:$USER /var/www/your-folder-site-name
```

```bash
sudo chmod 775 /var/www/your-folder-site-name
```
<!--adsense-->
## Ghost 설치하기 {#install-ghost}

Ghost 사이트를 설치할 폴더로 이동합니다.

```bash
cd /var/www/your-folder-site-name
```

폴더 안에서 다음 명령어를 실행합니다.

```bash
ghost install
```

잠시 기다리면 아래 질문들이 나옵니다. 각 질문 옆에 제가 선택한 설정을 적어 뒀습니다.

```bash
Enter your blog URL: # 도메인 이름을 입력하세요. 개발 환경에서만 localhost를 사용하세요.
Enter your MySQL hostname: # localhost를 그대로 쓰려면 Enter를 누르세요.
Enter your MySQL username: root # 다른 사용자를 만들었다면 해당 이름을 입력하세요.
Enter your MySQL password: # MySQL을 설정할 때 지정한 비밀번호를 입력하세요.
Enter your Ghost database name: # Enter를 누르세요.
Setting up "ghost" system user
? Do you wish to set up "ghost" mysql user? (Y/n) : Y
Do you wish to set up Nginx? (Y/n) : Y # NGINX 설정 파일을 자동으로 생성합니다.
Setting up SSL : # 인증서를 나중에 직접 추가할 예정이므로 N을 선택합니다.
Setting up Systemd: # 부팅할 때 사이트를 자동으로 시작하려면 Y를 선택합니다.
Do you want to start Ghost?: N # 아직 설정이 남았으니 N을 선택합니다.
```
<!--adsense-->
# Certbot과 Let's Encrypt 인증서 설정하기 {#setting-up-certbot-and-letsencrypt-certificates}

Ubuntu에 Certbot 패키지가 이미 설치돼 있다면 다음 단계로 넘어가기 전에 기존 패키지를 제거해야 할 수도 있습니다.

```bash
sudo apt-get remove certbot
```

아래 명령어로 snapd를 최신 상태로 업데이트합니다.

```bash
sudo snap install core; sudo snap refresh core
```

## Certbot 설치하기 {#installing-certbot}

```bash
sudo snap install --classic certbot
```

## 명령어 경로 설정하기 {#make-the-command-available}

터미널에서 `certbot` 명령어를 바로 실행할 수 있도록 아래 명령어로 링크를 만듭니다.

```bash
sudo ln -s /snap/bin/certbot /usr/bin/certbot
```
<!--adsense-->
## NGINX와 Cloudflare 플러그인 설치하기 {#installing-nginx-and-cloudflare-plugins}

### NGINX 플러그인 설치하기 {#installing-nginx-plugin}

사이트 설정 파일에 인증서를 자동으로 적용하려고 Certbot의 NGINX 플러그인을 설치했습니다.

```bash
sudo apt install certbot python3-certbot-nginx
```

### Cloudflare 플러그인 설치 및 설정하기 {#installing-and-setting-up-cloudflare-plugin}

사이트를 설치할 컴퓨터에 공인 IP가 없어서 Cloudflare DNS를 통해 도메인 소유권을 확인하고 인증서를 발급받기로 했습니다. 먼저 Certbot 플러그인을 설치합니다.

```bash
sudo apt install certbot python3-certbot-dns-cloudflare
```

---
<!--adsense-->
### Cloudflare API 인증 정보 확인하기 {#generate-an-api-token-for-cloudflare}

> 여기까지 진행했다면 도메인을 Cloudflare에 추가하고 DNS 관리도 Cloudflare에 맡긴 상태라고 가정하겠습니다.

---

- [Cloudflare API 토큰 관리 페이지](https://dash.cloudflare.com/profile/api-tokens)를 엽니다.
- 제가 당시 사용한 키는 **Global API Key** 옆의 **View**를 누르면 확인할 수 있습니다.
- 다음 단계에서 이 키를 사용했습니다. 전역 키는 계정 전체에 접근할 수 있어 새로 설정할 때는 [Certbot 문서에서 권장하는 제한된 권한의 API 토큰](https://certbot-dns-cloudflare.readthedocs.io/en/stable/)을 사용하세요. 토큰을 사용할 때는 인증 정보 파일 형식도 달라집니다.

### 서버에 Cloudflare API 인증 정보 저장하기 {#store-the-cloudflare-api-token-on-the-server}

---

아래 예시는 당시 사용한 전역 API 키 방식입니다. 키를 보관할 파일을 만듭니다.

```bash
# 파일을 보관할 폴더 생성
sudo mkdir -p /etc/letsencrypt/secrets
# 파일 생성
sudo touch /etc/letsencrytp/secrets/cloudflare.ini
# 파일 권한 설정
sudo chown root:root /etc/letsencrypt/cloudflare.ini
sudo chmod 600 /etc/letsencrypt/cloudflare.ini
```

이제 파일에 인증 정보를 입력합니다.

```bash
sudo nano /etc/letsencrypt/secrets/cloudflare.ini
```

Cloudflare 계정의 이메일 주소와 앞에서 확인한 API 키를 넣습니다.

```bash
# Certbot이 사용할 Cloudflare API 인증 정보
dns_cloudflare_email = # Cloudflare 로그인 이메일
dns_cloudflare_api_key = # 앞에서 확인한 API 키
```
<!--adsense-->
### Certbot으로 인증서 요청하기 {#request-your-certificate-with-certbot}

---

```bash
sudo certbot certonly --dns-cloudflare --dns-cloudflare-credentials /etc/letsencrypt/secrets/cloudflare.ini
```

갱신 알림을 받을 이메일 주소를 입력하고 이용 약관에 동의한 다음 인증서를 발급받을 도메인을 입력합니다. Ghost 사이트에 사용할 도메인입니다.

```bash
Enter email address (used for urgent renewal and security notices) (Enter 'c' to
cancel): # 이메일 주소 입력
- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
Please read the Terms of Service at
https://letsencrypt.org/documents/LE-SA-v1.2-November-15-2017.pdf. You must
agree in order to register with the ACME server at
https://acme-v02.api.letsencrypt.org/directory
- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
(A)gree/(C)ancel: a

- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
Would you be willing to share your email address with the Electronic Frontier
Foundation, a founding partner of the Let's Encrypt project and the non-profit
organization that develops Certbot? We'd like to send you email about our work
encrypting the web, EFF news, campaigns, and ways to support digital freedom.
- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
(Y)es/(N)o: n
Please enter in your domain name(s) (comma and/or space separated)  (Enter 'c'
to cancel): your-site-domain
Obtaining a new certificate
Performing the following challenges:
dns-01 challenge for your-site-domain
Waiting 10 seconds for DNS changes to propagate
Waiting for verification...
Cleaning up challenges

IMPORTANT NOTES:
 - Congratulations! Your certificate and chain have been saved at:
   /etc/letsencrypt/live/your-site-domain/fullchain.pem
   Your key file has been saved at:
   /etc/letsencrypt/live/your-site-domain/privkey.pem
   Your cert will expire on 2022-09-11. To obtain a new or tweaked
   version of this certificate in the future, simply run certbot
   again. To non-interactively renew *all* of your certificates, run
   "certbot renew"
 - Your account credentials have been saved in your Certbot
   configuration directory at /etc/letsencrypt. You should make a
   secure backup of this folder now. This configuration directory will
   also contain certificates and private keys obtained by Certbot so
   making regular backups of this folder is ideal.
 - If you like Certbot, please consider supporting our work by:

   Donating to ISRG / Let's Encrypt:   https://letsencrypt.org/donate
   Donating to EFF:                    https://eff.org/donate-le
```
<!--adsense-->
### Certbot으로 NGINX 사이트 설정에 인증서 적용하기 {#telling-certbot-to-add-the-certificates-to-the-nginx-config-file-of-your-site}

---

Certbot이 인증서를 자동으로 적용하도록 아래 명령어를 실행합니다.

```bash
sudo certbot --nginx
```

실행 후 아래와 같은 오류가 나올 수 있습니다.

```bash
Plugins selected: Authenticator nginx, Installer nginx
No names were found in your configuration files. Please enter in your domain
name(s) (comma and/or space separated)  (Enter 'c' to cancel):
```

오류 메시지를 보면 Certbot이 도메인 이름에 맞는 서버 설정을 찾지 못했습니다. Ghost가 `sites-available`에 설정 파일을 만들어 뒀는데도 Certbot이 해당 설정을 읽지 못하고 있었습니다.

저는 `nginx.conf`를 수정해 `sites-enabled` 경로를 포함하도록 했습니다.

```bash
# nginx.conf 파일 수정
sudo nano /etc/nginx/nginx.conf
```

`http {}` 블록 안에 다음 줄을 추가합니다.

```bash
include /etc/nginx/sites-enabled/*;
```

저장하고 NGINX 설정을 다시 불러옵니다.

```bash
sudo systemctl reload nginx
```

이제 `Certbot` 명령어를 다시 실행하면 아래와 같은 결과가 나옵니다.

```bash
# 설정 파일에 인증서를 적용하는 명령어
sudo certbot --nginx
# 실행 결과
Plugins selected: Authenticator nginx, Installer nginx

Which names would you like to activate HTTPS for?
- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
1: yourdomainname
- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
Select the appropriate numbers separated by commas and/or spaces, or leave input
blank to select all options shown (Enter 'c' to cancel): 1
Cert not yet due for renewal

You have an existing certificate that has exactly the same domains or certificate name you requested and isn't close to expiry.
(ref: /etc/letsencrypt/renewal/yoursite.conf)

What would you like to do?
- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
1: Attempt to reinstall this existing certificate
2: Renew & replace the cert (limit ~5 per 7 days)
- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
Select the appropriate number [1-2] then [enter] (press 'c' to cancel): 1
Keeping the existing certificate
Deploying Certificate to VirtualHost /etc/nginx/conf.d/yoursite.conf

Please choose whether or not to redirect HTTP traffic to HTTPS, removing HTTP access.
- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
1: No redirect - Make no further changes to the webserver configuration.
2: Redirect - Make all requests redirect to secure HTTPS access. Choose this for
new sites, or if you're confident your site works on HTTPS. You can undo this
change by editing your web server's configuration.
- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
Select the appropriate number [1-2] then [enter] (press 'c' to cancel): 2
Redirecting all traffic on port 80 to ssl in /etc/nginx/conf.d/yoursite.conf

- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
Congratulations! You have successfully enabled https://yourdomainname

You should test your configuration at:
https://www.ssllabs.com/ssltest/analyze.html?d=yourdomain
```

사이트의 `conf` 파일을 열어 보면 인증서 경로와 관련 설정이 추가돼 있습니다.

> 갱신 옵션은 `certbot --help`로 확인할 수 있습니다. `sudo certbot renew`는 관리 중인 인증서 가운데 갱신 시기가 된 인증서를 갱신합니다. 여러 도메인 중 특정 도메인의 인증서만 강제로 다시 발급받을 때 쓴 명령어는 `certbot certonly --force-renew -d yourdomain.com`입니다.


<!--adsense-->
## Cloudflare Tunnel 설정하기 {#setting-up-cloudflare-tunnel}

---

### cloudflared 서비스 설치하기 {#install-the-cloudflared-service}

**참고**

> 제가 `Zero Trust Dashboard` 대신 터널을 직접 설정한 이유를 잠깐 설명할게요.
>
> 1 - 당시에는 대시보드에서 선택할 수 있는 설정이 직접 구성할 때보다 적었습니다.
>
> **제가 겪은 예를 들어 볼게요.**
>
> 대시보드에서 터널을 만들고 Ghost가 실행 중인 `localhost:2368`로 연결했더니 `ERR_TOO_MANY_REDIRECTS` 오류가 났습니다. 몇 시간 동안 원인을 찾다가 아래처럼 NGINX의 HTTPS 주소를 사용하고 `noTLSVerify`를 `true`로 설정하니 제 환경에서는 사이트가 열렸습니다. 당시 대시보드에서 이 옵션을 찾지 못해서 직접 설정 파일을 작성했습니다.

먼저 `root` 사용자로 전환합니다.

```bash
# root 사용자로 전환
sudo su
```

`root`로 전환한 다음 아래 명령어를 실행합니다.

```bash
wget -q https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb && dpkg -i cloudflared-linux-amd64.deb
```

이 명령어로 cloudflared 패키지를 내려받아 설치합니다.

<!--adsense-->

### cloudflared 인증하기 {#authenticate-cloudflared}

---

```bash
cloudflared tunnel login
```

위 명령어를 실행하면 다음 두 가지 작업이 진행됩니다.

- 브라우저가 열리면 Cloudflare 계정에 로그인한 뒤 도메인을 선택합니다. 로그인 후 필요한 페이지가 열리지 않으면 터미널에 표시된 링크를 클릭하세요.
- [cloudflared 기본 디렉터리](https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/install-and-setup/tunnel-useful-terms/#default-cloudflared-directory)에 계정 인증서인 [cert.pem 파일](https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/install-and-setup/tunnel-useful-terms/#cert-pem)이 생성됩니다.

### 터널 만들기 {#creating-the-tunnel}

---

아래 명령어로 터널을 만듭니다.

```bash
# 터널 생성
cloudflared tunnel create <NAME>
# 이 명령어가 하는 일
# 1 - 지정한 이름과 터널 UUID를 연결해
# 터널을 만듭니다. 이 시점에는 아직
# 터널을 통한 연결이 활성화되지 않았습니다.
# 2 - cloudflared 기본 디렉터리에 터널 인증 정보 파일을 만듭니다.
# 3 - .cfargotunnel.com의 하위 도메인을 만듭니다.
# 출력 결과에서 터널 UUID와
# 터널 인증 정보 파일 경로를 적어 두세요.

# 터널이 만들어졌는지 확인
cloudflared tunnel list
# 직접 만든 터널뿐 아니라
# Zero Trust 대시보드에서 만든 터널도 표시됩니다.
```

터널을 만들었으면 `.cloudflared` 폴더 안에 `config.yml` 파일을 만듭니다. 이 파일에 터널이 어느 주소의 어떤 서비스로 요청을 전달할지 지정합니다.

이 폴더에는 터널 인증 정보도 들어 있습니다. 그래서 저는 {{< post-link "backup-linux-permissions" "Linux 권한을 유지한 채 폴더를 백업" >}}할 때 백업 파일을 다른 사람이 볼 수 없는 곳에 보관합니다.

```bash
# .cloudflared 폴더로 이동
cd ~/.cloudflared
# 이 디렉터리에서 ls를 실행하면 파일 두 개가 보입니다.
ls
cert.pem the-tunnel-you-created-UUID.json

# 설정 파일 생성
touch config.yml


# 파일을 열어 아래 내용 입력
nano config.yml
```

설정 파일에 아래 내용을 추가합니다.

```vim
tunnel: your-tunnel-UUID
credentials-file: /home/$USER/.cloudflared/your-tunnel-UUID.json

ingress:
  - hostname: your-domain-name
    service: https://localhost:443
    originRequest:
      noTLSVerify: true
  - service: http_status:404
```

- **hostname**에는 Ghost 설치 과정에서 입력한 것과 같은 도메인 이름을 넣습니다.

- **service**에는 인증서를 적용한 NGINX의 주소를 넣습니다. NGINX가 요청을 전달하므로 Ghost가 실행 중인 `localhost:2368`로 직접 연결하지 않습니다.

- **originRequest**는 원본 서버에 요청을 보낼 때 적용할 설정입니다.

  - **noTLSVerify: true**는 제 환경에서 사용한 설정입니다. 이 옵션은 [원본 서버의 TLS 인증서 검증을 끕니다](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/configure-tunnels/cloudflared-parameters/origin-parameters/#notlsverify). 새로 설정한다면 인증서와 호스트 이름을 맞춰 검증을 켜 두는 편이 좋습니다.

### 트래픽을 터널로 보내기 {#route-the-traffic}

---

이제 트래픽이 터널로 향하도록 CNAME 레코드를 연결합니다.

```bash
cloudflared tunnel route dns <UUID or NAME> <your-domain>
```
<!--adsense-->
### 터널 실행하기 {#run-the-tunnel}

---

터널을 실행하고 정상적으로 작동하는지 확인합니다.

```bash
cloudflared tunnel run <UUID or NAME>
# Ctrl+C로 중지할 수 있습니다.
```

터널을 서비스로 실행하려면 Cloudflare의 [Linux에서 서비스로 실행하기](https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/run-tunnel/as-a-service/linux/) 가이드를 참고하세요.

## Ghost 실행하기 {#running-ghost}

---

Ghost를 systemd에 등록했다면 서비스를 시작하기만 하면 됩니다.

```bash
# 서비스 이름이 다르다면 아래 경로에서 확인하세요.
# /etc/systemd/system/ or /lib/systemd/systemd/
sudo systemctl start ghost_yourdomain  # stop, disable, enable도 사용할 수 있습니다.
# 또는
sudo service ghost_yourdomain start # stop, disable, enable도 사용할 수 있습니다.
```

직접 실행하면서 정상적으로 작동하는지 확인하고 싶다면 Ghost를 설치한 폴더로 이동합니다.

```bash
cd /var/www/yoursite
```

그다음 아래 명령어로 Ghost를 실행합니다.

```bash
ghost run
```

디버그 모드로 실행하면 어느 지점에서 문제가 발생하는지 확인할 수 있습니다. 종료하려면 `Ctrl + C`를 누르세요.

<!--adsense-->

### 알려진 문제 {#known-issues}

---

오래된 PC에서 Ghost를 실행할 때 프로필 사진이나 글에 넣을 이미지를 올리는 순간 아무런 메시지 없이 Ghost가 종료될 수 있습니다. 제 경우에는 CPU가 `SSE4.2`를 지원하는지부터 확인했습니다.

당시 사용한 이미지 처리 라이브러리 `sharp`에서 `SSE4.2`를 지원하지 않는 구형 CPU가 문제가 될 수 있었기 때문입니다.

제가 사용한 우회 방법은 `imageOptimization`을 끄는 것이었습니다. 운영 환경 설정 파일인 `config.production.json`에 아래 내용을 추가했습니다.

```json
  "imageOptimization": {
    "resize": false,
    "srcsets": false
  }
```

이렇게 하니 사이트에 이미지를 올릴 수 있었습니다. **다만** `imageOptimization`을 끈 상태에서 `Publication cover` 이미지를 올리면 제 환경에서는 여전히 Ghost가 종료됐습니다. 이 점은 참고하세요.
