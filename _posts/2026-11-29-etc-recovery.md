---
layout: post
title: "Восстановление только /etc: как спасать конфигурации после поломки"
description: "Как восстанавливать только каталог /etc в Arch Linux: из бэкапов, с использованием tar, pacman -Qkk и бэкапа системы перед обновлениями"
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
<p>Казус знакомый каждому админу Arch Linux: после <code>sudo pacman -Syu</code> что-то пошло не так, конфигурационные файлы в <code>/etc</code> переименованы в `<code>.pacsave</code>` или `<code>.pacnew</code>`, и система перестала работать с правильными настройками. В этом гайде мы разберем, как эффективно восстанавливать только <code>/etc</code> без переустановки всей системы.</p>

<h2>Почему теряются настройки /etc</h2>

<p>После обновления pacman может создать резервные копии конфигов:</p>

<ul>
 <li><code>.pacsave</code> — старая версия файла сохранена, если pacman не смог его обновить</li>
 <li><code>.pacnew</code> — новая версия файла сохранена, старая версия заменена</li>
 <li>Полное удаление пакета с <code>--remove</code> может удалить его конфиги</li>
</ul>

<p>Восстановление только <code>/etc</code> — это быстрое way вернуться к рабочему состоянию.</p>

<h2>Способ 1: Ручное восстановление из .pacsave/.pacnew</h2>

<p>После обновления pacman оставляет заметки в конце транзакции. Чем руководствоваться:</p>

<pre><code># Показать все .pacnew файлы в /etc
find /etc -name "*.pacnew" -type f

# Показать все .pacsave файлы в /etc
find /etc -name "*.pacsave" -type f

# Сравнить .pacnew с оригиналом (если оригинал всё ещё есть)
diff /etc/somefile.conf.pacnew /etc/somefile.conf</code></pre>

<h3>Восстановление из .pacsave</h3>

<pre><code># Восстановить старую версию из sauve
sudo mv /etc/somefile.conf.pacsave /etc/somefile.conf

# Или вручную скопировать из бэкапа
sudo cp /backup/etc/somefile.conf /etc/somefile.conf</code></pre>

<h3>Восстановление из .pacnew</h3>

<pre><code># Применить новую версию конфига
sudo mv /etc/somefile.conf.pacnew /etc/somefile.conf

# Или вручную обновить настройки в новом файле</code></pre>

<h2>Способ 2: Восстановление из снапшота Btrfs</h2>

<p>Если используете Btrfs и делали снапшоты перед обновлением (как в статье про снэпшоты):</p>

<pre><code># Показать список снапшотов Btrfs
sudo btrfs snapshot list /

# Восстановить /etc из снапшота
# Монтируем рвень с снапшотом и копируем
sudo mkdir /tmp/btrfs-snapshot
sudo mount -o subvol=@_snapshot_name /dev/sdaX /tmp/btrfs-snapshot
sudo cp -a /tmp/btrfs-snapshot/etc/* /etc/
sudo umount /tmp/btrfs-snapshot
rmdir /tmp/btrfs-snapshot</code></pre>

<h2>Способ 3: Использование tar-архива (предварительная подготовка)</h2>

<p>Лучше всего заранее сделать архив /etc, чтобы восстанавливать его по мере необходимости:</p>

<pre><code# Создать архив /etc перед обновлением (лучше всего регулярно, например, раз в неделю)
sudo tar -czf /etc-backup-$(date +%Y%m%d).tar.gz -C / etc

# Или исключить определенные файлы
sudo tar -czf /etc-backup-$(date +%Y%m%d).tar.gz \
  --exclude=/etc/udev \
  --exclude=/etc/pacman.d \
  -C / etc

# Восстановить из архива
sudo tar -xzf /etc-backup-20261129.tar.gz -C /

# Проверить целостность после восстановления
sudo pacman -Qkk</code></pre>

<h2>Способ 4: pacman -Qkk — проверка целостности файлов</h2>

<p>После восстановления /etc всегда полезно проверить, не повреждены ли файлы pacman-ом:</p>

<pre><code># Проверить все установленные пакеты на конфликты файлов
sudo pacman -Qkk

# Список файлов, которые не принадлежат ни одному пакету
sudo pacman -Qkk | grep "invalid or corrupted"

# Повторная установка проблемного пакета
sudo pacman -S --overwrite "conflicting-file" package-name</code></pre>

<h2>Автоматизация бэкапа /etc</h2>

<p>Лучше всего сделать привычку создавать снапшот /etc перед каждым крупным обновлением:</p>

<pre><code# Автоматический бэкап перед обновлением через pacman hook
/etc/pacman.d/hooks/99-etc-backup.hook
[Trigger]
Type = Package
Operation = Upgrade
Operation = Install
Operation = Remove
Target = *

[When]
PreTransaction

[Exec]
Description = Creating /etc backup before upgrade
Exec = /bin/tar -czf /etc-backup-$(date +%Y%m%d-%H%M%S).tar.gz -C / etc
Exec = /bin/true</code></pre>

<h2>Частые случаи</h2>

<h3>Ситуация: После обновления NVIDIA пропали настройки xorg.conf</h3>

<pre><code># Проверить .pacnew файлы
find /etc -name "*.pacnew"

# Восстановить, если новая версия правильная
sudo mv /etc/X11/xorg.conf.pacnew /etc/X11/xorg.conf</code></pre>

<h3>Ситуация: Сломались настройки сети после обновления</h3>

<pre><code># Восстановить из снапшота Btrfs
sudo btrfs subvolume list /
# или из tar-архива
sudo tar -xzf /etc-backup-*.tar.gz -C /</code></pre>

<h2>Полезные команды</h2>

<ul>
 <li><code>find /etc -name "*.pacnew"</code> — найти новые конфиги</li>
 <li><code>find /etc -name "*.pacsave"</code> — найти старые конфиги</li>
 <li><code>pacman -Qkk</code> — проверить целостность файлов</li>
 <li><code>tar -czf backup.tar.gz -C / etc</code> — создать бэкап</li>
</ul>

<h2>Заключение</h2>

<p>Восстановление только <code>/etc</code> — одна из самых частых операций после поломки системы от обновлений. Главные способы:</p>

<ol>
 <li>Ручное восстановление из <code>.pacnew</code>/<code>.pacsave</code> (быстро, но вручную)</li>
 <li>Восстановление из Btrfs снапшота (если используете Btrfs)</li>
 <li>Восстановление из tar-архива (если делали заранее)</li>
</ol>

<p><small>Эта статья является частью серии по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/2026-11-29-system-recovery-offline.md">Статья про офлайн-восстановление</a></small></p>
