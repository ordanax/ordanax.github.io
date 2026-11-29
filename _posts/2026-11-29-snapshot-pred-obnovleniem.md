---
layout: post
title: "Снэпшот перед обновлением: привычка, которая спасает"
description: "Как делать снапшоты системы перед обновлением Arch Linux: Timeshift, Snapper, Btrfs стратегия и скрипт pacman hook"
date: 2026-11-29 00:00:00 +0300
permalink: /snapshot-pred-obnovleniem
categories:
  - linux
  - arch linux
  - system
tags:
  - arch-linux
  - snapper
  - timeshift
  - btrfs
  - backup
---
<p>Многие пользователи Arch Linux боятся команды <code>sudo pacman -Syu</code> — вдруг сломается система, исчезнет загрузчик или перестанут работать драйверы? Хорошая привычка — всегда делать снапшот (снимок состояние системы) перед обновлением. В этом гайде мы разберем, как это сделать правильно с помощью различных инструментов и стратегий.</p>

<h2>Почему делать снапшот перед обновлением</h2>

<p>После люстрого <code>pacman -Syu</code> могут произойти:</p>

<ul>
 <li>Обновленное ядро не загружается (GRUB поврежден)</li>
 <li>Драйверы NVIDIA/AMD перестают работать</li>
 <li>Обновленные библиотеки ломают приложения</li>
 <li>Конфигурационные файлы перезаписаны неправильно</li>
</ul>

<p>Снапшот позволяет вернуться к Working состоянию за几分钟, не переустанавливая систему.</p>

<h2>Способ 1: Timeshift — самый простой для новичков</h2>

<p>Timeshift создает снапшоты файловой системы (поддерживает Btrfs, ext4, rsync). Это самый удобный способ для начинающих.</p>

<h3>Установка Timeshift</h3>

<pre><code># Установка для Btrfs (рекомендуется)
sudo pacman -S timeshift

# Или для ext4 с rsync
sudo pacman -S timeshift-rsync</code></pre>

<h3>Создание снапшота перед обновлением</h3>

<pre><code># Создать ручной снапшот перед -Syu
sudo timeshift --create --comments "Before pacman -Syu $(date +%Y-%m-%d)"

# Или через графический интерфейс
# Запустить timeshift-gtk и нажать "Create"</code></pre>

<h3>Восстановление после поломки</h3>

<pre><code># Выбрать снапшот в меню Timeshift
# Нажать "Restore" и следовать инструкциям</code></pre>

<h2>Способ 2: Snapper — для Btrfs (Arch по умолчанию)</h2>

<p>Snapper интегрирован в систему Arch Linux и работает с Btrfs "из коробки". Он создает автоматические снапшоты перед важными операциями.</p>

<h3>Настройка Snapper</h3>

<pre><code># Установка (обычно уже есть)
sudo pacman -S snapper

# Инициализация для Btrfs
sudo snapper -c root create-config

# Настройка планировщика снапшотов
sudo systemctl enable snapper.timer</code></pre>

<h3>Автоматический снапшот перед обновлением</h3>

<p>Можно создать ALPM hook, который будет создавать снапшот автоматически перед каждым обновлением pacman:</p>

<pre><code>/etc/pacman.d/hooks/99-snapper-before-upgrade.hook
[Trigger]
Type = Package
Operation = Upgrade
Operation = Install
Operation = Remove
Target = *

[Action]
Description = Creating Snapper snapshot before upgrade
When = PreTransaction
Exec = /usr/bin/snapper -c root create --type first --description "Before package upgrade: $(date +%Y-%m-%d %H:%M:%S)"
Exec = /bin/true</code></pre>

<h3>Просмотр и восстановление снапшотов</h3>

<pre><code># Список снапшотов
sudo snapper -c root list

# Восстановление системы (через Btrfs ручным способом или systemd)
# Или использовать YaST (для openSUSE, но концепт тот же)</code></pre>

<h2>Способ 3: Собственный pacman hook (легковесный вариант)</h2>

<p>Если не нужен полноценный Timeshift/Snapper, можно сделать простой скрипт-хук pacman, который создает снапшот Btrfs подvolume перед обновлением.</p>

<h3>Скрипт хука</h3>

<p>Создайте файл <code>/etc/pacman.d/hooks/99-btrfs-snapshot.hook</code>:</p>

<pre><code>[Trigger]
Type = Package
Operation = Upgrade
Operation = Install
Operation = Remove
Target = *

[Description]
Creating Btrfs snapshot before package operation

[When]
PreTransaction

[Exec]
Description = Btrfs snapshot creation
Exec = /usr/local/bin/btrfs-snapshot-hook.sh</code></pre>

<h3>Скрипт /usr/local/bin/btrfs-snapshot-hook.sh</h3>

<pre><code>#!/bin/bash
# Создаем снапшот корневого подvolume перед обновлением
TIMESTAMP=$(date +%Y%m%d-%H%M%S)
SNAP_NAME="before-upgrade-${TIMESTAMP}"

# Проверяем, что мы на Btrfs
if mount | grep -q "on / "; then
    ROOT_MOUNT=$(mount | grep "on / " | awk '{print $3}')
    BTRFS_ROOT=$(findmnt -n -o FSTYPE -T "$ROOT_MOUNT" | grep btrfs)
    
    if [ -n "$BTRFS_ROOT" ]; then
        # Создаем снапшот подvolume @
        btrfs snapshot create "@_${SNAP_NAME}" /"${BTRFS_ROOT#/}" 2>/dev/null
        
        # Удаляем старые снапшоты старше 7 дней (оставить последние 7)
        find / -path "*/@_*" -type d -mtime +7 | while read snap; do
            btrfs snapshot delete "$snap" 2>/dev/null
        done
        
        echo "Снапшот created: $SNAP_NAME"
    fi
fi</code></pre>

<h3>Сделаем скрипт исполняемым</h3>

<pre><code>sudo chmod +x /usr/local/bin/btrfs-snapshot-hook.sh</code></pre>

<h2>Сравнение инструментов</h2>

<table>
 <thead>
  <tr>
   <th>Инструмент</th>
   <th>Файловая система</th>
   <th>Сложность</th>
   <th>Автоматизация</th>
  </tr>
 </thead>
 <tbody>
  <tr>
   <td>Timeshift</td>
   <td>Btrfs, ext4 (rsync), XFS</td>
   <td>Низкая</td>
   <middle>Высокая (GUI + CLI)</middle>
  </tr>
  <tr>
   <td>Snapper</td>
   <td>Btrfs (нативный)</td>
   <middle>Средняя</td>
   <middle>Высокая (timer + hooks)</middle>
  </tr>
  <tr>
   <td>Ручной Btrfs snapshot</td>
   <td>Btrfs</td>
   <middle>Средняя</td>
   <middle>Можно через хуки pacman</middle>
  </tr>
 </tbody>
</table>

<h2>Частые вопросы</h2>

<h3>Как удалить старые снапшоты и освободить место</h3>
<pre><code># Timeshift: в интерфейсе нажать "Cleanup" или
sudo timeshift --delete --type snapshot --tags @ --btrfs-subvolume-delete --by-number 7

# Snapper
sudo snapper --type number delete 1 2 3 4 5 6 7 8 9 10

# Ручной Btrfs
sudo btrfs snapshot delete /@_old_snapshot_name
</pre></p>

<h3>Снапшот не создается? Возможные причины</h3>
<ul>
 <li>Нет свободного места на диске (Btrfs может ограничивать количество снапшотов)</li>
 <li>Неправильные настройки подvolume</li>
 <li>Ошибки прав доступа</li>
</ul>

<h3>Можно ли удалять снапшоты, если система работает?</h3>
<p>Да, можно удалять старые, но лучше оставить последних 3-5 штук на случай emergency rollback.</p>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.archlinux.org/title/Timeshift">ArchWiki: Timeshift</a> — официальная документация</li>
 <li><a href="https://wiki.archlinux.org/title/Snapper">ArchWiki: Snapper</a> — настройка для Btrfs</li>
 <li><a href="https://btrfs.readthedocs.io/">Btrfs documentation</a> — работа с снапшотами</li>
</ul>

<h2>Заключение</h2>

<p>Делать снапшот перед обновлением — это дешевая страховка, которая спасает кучу времени и нервов. Выберите инструмент, который вам комфортнее:</p>

<ul>
 <li>Для быстрого старта — Timeshift (простой интерфейс)</li>
 <li>Для интеграции с Arch Btrfs — Snapper (нативный инструмент)</li>
 <li>Для минимализма — собственный pacman hook с btrfs snapshot</li>
</ul>

<p><small>Эта статья является частью серии по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/2026-11-29-pacman-paket-rollback.md">Статья про откат пакетов</a></small></p>
