---
layout: post
title: "Восстановление только /etc: как спасать конфигурации после поломки"
description: "Как восстанавливать каталог /etc в Arch Linux: файлы .pacsave и .pacnew, снапшоты Btrfs и tar-архивы"
date: 2026-11-29 00:00:00 +0300
permalink: /etc-recovery
categories:
  - linux
  - arch linux
  - system
tags:
  - arch-linux
  - etc
  - backup
  - recovery
  - config
---
<p>Казус знакомый каждому администратору Arch Linux: после <code>sudo pacman -Syu</code> что-то пошло не так, конфигурационные файлы в <code>/etc</code> переименованы в <code>.pacsave</code> или <code>.pacnew</code>, и система перестала работать с правильными настройками. В этом гайде разобрано, как эффективно восстанавливать только <code>/etc</code> без переустановки всей системы.</p>

<h2>Почему теряются настройки /etc</h2>

<p>После обновления pacman может создать резервные копии конфигов:</p>

<ul>
 <li><code>.pacsave</code>, старая версия файла сохранена, если pacman не смог его обновить</li>
 <li><code>.pacnew</code>, новая версия файла сохранена, старая версия заменена</li>
 <li>Полное удаление пакета с <code>-R</code> может удалить его конфиги</li>
</ul>

<p>Восстановление только <code>/etc</code>, это быстрый способ вернуться к рабочему состоянию.</p>

<h2>Способ 1: ручное восстановление из .pacsave и .pacnew</h2>

<p>После обновления pacman оставляет заметки в конце транзакции:</p>

<pre><code># Показать все .pacnew файлы в /etc
find /etc -name "*.pacnew" -type f

# Показать все .pacsave файлы в /etc
find /etc -name "*.pacsave" -type f

# Сравнить .pacnew с оригиналом
diff /etc/somefile.conf.pacnew /etc/somefile.conf</code></pre>

<h3>Восстановление из .pacsave</h3>

<pre><code># Восстановить старую версию
sudo mv /etc/somefile.conf.pacsave /etc/somefile.conf

# Или скопировать из бэкапа
sudo cp /backup/etc/somefile.conf /etc/somefile.conf</code></pre>

<h3>Восстановление из .pacnew</h3>

<pre><code># Применить новую версию конфига
sudo mv /etc/somefile.conf.pacnew /etc/somefile.conf</code></pre>

<h2>Способ 2: восстановление из снапшота Btrfs</h2>

<p>Если используете Btrfs и делали снапшоты перед обновлением:</p>

<pre><code># Показать список снапшотов Btrfs
sudo btrfs snapshot list /

# Монтируем нужный подтом и копируем конфиги
sudo mkdir /tmp/btrfs-snapshot
sudo mount -o subvol=@_snapshot_name /dev/sdaX /tmp/btrfs-snapshot
sudo cp -a /tmp/btrfs-snapshot/etc/. /etc/
sudo umount /tmp/btrfs-snapshot
rmdir /tmp/btrfs-snapshot</code></pre>

<h2>Способ 3: tar-архив, подготовленный заранее</h2>

<p>Лучше всего заранее сделать архив <code>/etc</code>, чтобы восстанавливать его по мере необходимости:</p>

<pre><code># Создать архив /etc перед обновлением
sudo tar -czf /etc-backup-$(date +%Y%m%d).tar.gz -C / etc

# Исключить ненужные каталоги
sudo tar -czf /etc-backup-$(date +%Y%m%d).tar.gz \
  --exclude=etc/udev \
  --exclude=etc/pacman.d \
  -C / etc

# Восстановить из архива
sudo tar -xzf /etc-backup-20261129.tar.gz -C /

# Проверить целостность после восстановления
sudo pacman -Qkk</code></pre>

<h2>Способ 4: pacman -Qkk, проверка целостности файлов</h2>

<pre><code># Проверить все установленные пакеты
sudo pacman -Qkk

# Найти поврежденные файлы
sudo pacman -Qkk | grep -i "invalid or corrupted"

# Повторная установка проблемного пакета
sudo pacman -S --overwrite "*" имя-пакета</code></pre>

<h2>Автоматизация бэкапа /etc</h2>

<p>Можно сделать так, чтобы архив создавался перед каждым крупным обновлением:</p>

<pre><code># /etc/pacman.d/hooks/99-etc-backup.hook
[Trigger]
Type = Package
Operation = Upgrade
Operation = Install
Operation = Remove
Target = *

[Action]
Description = Архив /etc перед обновлением
When = PreTransaction
Exec = /bin/tar -czf /etc-backup-$(date +%Y%m%d-%H%M%S).tar.gz -C / etc</code></pre>

<h2>Частые случаи</h2>

<h3>После обновления NVIDIA пропали настройки xorg.conf</h3>

<pre><code># Проверить .pacnew файлы
find /etc -name "*.pacnew"

# Применить новую версию, если она правильная
sudo mv /etc/X11/xorg.conf.pacnew /etc/X11/xorg.conf</code></pre>

<h3>Сломались настройки сети после обновления</h3>

<pre><code># Восстановить из снапшота Btrfs или tar-архива
sudo tar -xzf /etc-backup-*.tar.gz -C /</code></pre>

<h2>Полезные команды</h2>

<ul>
 <li><code>find /etc -name "*.pacnew"</code>, найти новые конфиги</li>
 <li><code>find /etc -name "*.pacsave"</code>, найти старые конфиги</li>
 <li><code>pacman -Qkk</code>, проверить целостность файлов</li>
 <li><code>tar -czf backup.tar.gz -C / etc</code>, создать бэкап</li>
</ul>

<h2>Заключение</h2>

<p>Восстановление только <code>/etc</code>, одна из самых частых операций после поломки системы обновлениями. Главные способы:</p>

<ol>
 <li>Ручное восстановление из <code>.pacnew</code> и <code>.pacsave</code>, быстро, но вручную</li>
 <li>Восстановление из Btrfs-снапшота, если используете Btrfs</li>
 <li>Восстановление из tar-архива, если сделали его заранее</li>
</ol>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/system-recovery-offline">Статья про офлайн-восстановление</a></small></p>
