---
layout: post
title: "Сетевые папки: подключение NFS и Samba"
description: "Как подключить сетевую папку по NFS или SMB: пакеты, проверка доступа, монтирование вручную и запись в fstab"
date: 2026-12-05 01:30:00 +0300
scheduled: true
permalink: /nfs-samba-klient
categories:
  - linux
  - arch linux
  - storage
tags:
  - arch-linux
  - network
  - nfs
  - samba
---
<p>Сетевые папки удобно подключать как обычные каталоги. Для <code>Unix</code>-сетей чаще используют <code>NFS</code>, для совместимости с <code>Windows</code> и домашними хранилищами берут <code>SMB</code>. В обоих случаях схема одинакова: установить клиент, проверить доступ, смонтировать, затем при необходимости добавить запись в <code>fstab</code>.</p>

<h2>Пакеты</h2>

<pre><code>sudo pacman -S nfs-utils cifs-utils
sudo systemctl status rpcbind
sudo systemctl enable --now rpcbind</code></pre>

<p><code>nfs-utils</code> нужен для <code>NFS</code>, <code>cifs-utils</code> для <code>SMB</code>. Служба <code>rpcbind</code> используется клиентом <code>NFS</code>. Если сеть недоступна, сначала проверьте маршрут и имя сервера, а не параметры монтирования.</p>

<h2>Подключение <code>NFS</code></h2>

<pre><code>showmount -e 192.168.1.10
sudo mkdir -p /mnt/nfs/share
sudo mount -t nfs 192.168.1.10:/srv/share /mnt/nfs/share
findmnt /mnt/nfs/share</code></pre>

<p>Команда <code>showmount -e</code> показывает экспортируемые каталоги. Если список пустой, проблема на сервере или в правах доступа. Для современной версии протокола можно явно указать <code>-o vers=4</code>.</p>

<h2>Подключение <code>SMB</code></h2>

<pre><code>sudo mkdir -p /mnt/smb/share
sudo mount -t cifs //192.168.1.10/share /mnt/smb/share \
  -o username=user,iocharset=utf8,vers=3.0

findmnt /mnt/smb/share</code></pre>

<p>Параметр <code>vers</code> задаёт версию протокола. Для старых устройств иногда нужен <code>vers=2.1</code>, но на новых системах лучше использовать <code>3.0</code> или выше. Кодировка <code>iocharset=utf8</code> помогает с именами файлов на кириллице.</p>

<h2>Хранение пароля</h2>

<pre><code># /etc/samba/credentials-share
username=user
password=secret
domain=WORKGROUP

sudo chmod 600 /etc/samba/credentials-share</code></pre>

<pre><code>sudo mount -t cifs //192.168.1.10/share /mnt/smb/share \
  -o credentials=/etc/samba/credentials-share,iocharset=utf8</code></pre>

<p>Пароль в командной строке виден в истории оболочки и списке процессов. Отдельный файл с правами <code>600</code> безопаснее. Для домашних систем можно ограничить доступ к этому файлу только <code>root</code>.</p>

<h2>Запись в <code>fstab</code></h2>

<pre><code># NFS
192.168.1.10:/srv/share  /mnt/nfs/share  nfs  defaults,_netdev,nofail  0  0

# SMB
//192.168.1.10/share  /mnt/smb/share  cifs  credentials=/etc/samba/credentials-share,iocharset=utf8,_netdev,nofail  0  0</code></pre>

<p>Параметр <code>_netdev</code> говорит системе, что ресурс сетевой. <code>nofail</code> не даёт загрузке зависнуть, если сервер недоступен. После правки проверьте монтирование командой <code>sudo mount -a</code>.</p>

<h2>Типичные проблемы</h2>

<ul>
  <li>сервер недоступен по имени, но доступен по адресу;</li>
  <li>закрыт порт на межсетевом экране;</li>
  <li>неверная версия <code>SMB</code>;</li>
  <li>нет прав на каталог на стороне сервера;</li>
  <li>в <code>fstab</code> забыли <code>_netdev</code> и <code>nofail</code>.</li>
</ul>

<h2>Итог</h2>

<p>Для <code>NFS</code> ставьте <code>nfs-utils</code>, для <code>SMB</code> нужен <code>cifs-utils</code>. Сначала монтируйте вручную, затем переносите рабочую команду в <code>fstab</code>. Для сетевых ресурсов всегда добавляйте <code>_netdev</code> и <code>nofail</code>, чтобы загрузка не зависела от чужого сервера.</p>
