---
layout: post
title: "Снэпшот перед обновлением: привычка, которая спасает"
description: "Как делать снапшоты системы перед обновлением Arch Linux: Timeshift, Snapper, Btrfs и pacman hook"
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
<p>Многие пользователи Arch Linux боятся команды <code>sudo pacman -Syu</code>. Вдруг сломается система, исчезнет загрузчик или перестанут работать драйверы? Хорошая привычка, всегда делать снапшот состояния системы перед обновлением. В этом гайде разобрано, как это сделать правильно с помощью различных инструментов и стратегий.</p>

<h2>Почему делать снапшот перед обновлением</h2>

<p>После обновления <code>pacman -Syu</code> могут произойти:</p>

<ul>
 <li>Обновленное ядро не загружается, GRUB поврежден</li>
 <li>Драйверы NVIDIA или AMD перестают работать</li>
 <li>Обновленные библиотеки ломают приложения</li>
 <li>Конфигурационные файлы перезаписаны неправильно</li>
</ul>

<p>Снапшот позволяет вернуться к рабочему состоянию за считанные минуты, не переустанавливая систему.</p>

<h2>Способ 1: Timeshift для новичков</h2>

<p>Timeshift создает снапшоты файловой системы, поддерживает Btrfs, ext4 и XFS. Это самый удобный способ для начинающих.</p>

<h3>Установка Timeshift</h3>

<pre><code># Для Btrfs, рекомендуется
sudo pacman -S timeshift

# Для ext4 через rsync
sudo pacman -S timeshift-rsync</code></pre>

<h3>Создание снапшота перед обновлением</h3>

<pre><code># Создать ручной снапшот перед -Syu
sudo timeshift --create --comments "Before pacman -Syu $(date +%Y-%m-%d)"

# Или через графический интерфейс
# Запустить timeshift-gtk и нажать Create</code></pre>

<h3>Восстановление после поломки</h3>

<p>Выберите снапшот в меню Timeshift, нажмите Restore и следуйте инструкциям.</p>

<h2>Способ 2: Snapper для Btrfs</h2>

<p>Snapper работает с Btrfs в Arch Linux по умолчанию и создает автоматические снапшоты перед важными операциями.</p>

<h3>Настройка Snapper</h3>

<pre><code># Установка, обычно уже есть
sudo pacman -S snapper

# Инициализация для Btrfs
sudo snapper -c root create-config /

# Включить таймер снапшотов
sudo systemctl enable snapper.timer</code></pre>

<h3>Автоматический снапшот перед обновлением</h3>

<p>Можно создать ALPM-хук, который будет делать снапшот перед каждым обновлением pacman:</p>

<pre><code># /etc/pacman.d/hooks/99-snapper-before-upgrade.hook
[Trigger]
Type = Package
Operation = Upgrade
Operation = Install
Operation = Remove
Target = *

[Action]
Description = Снапшот Snapper перед обновлением
When = PreTransaction
Exec = /usr/bin/snapper -c root create --type first --description "Before package upgrade"</code></pre>

<h3>Просмотр снапшотов</h3>

<pre><code># Список снапшотов
sudo snapper -c root list</code></pre>

<h2>Способ 3: собственный pacman hook</h2>

<p>Если не нужен полноценный Timeshift или Snapper, можно сделать простой хук, который создает Btrfs-снапшот перед обновлением.</p>

<pre><code># /etc/pacman.d/hooks/99-btrfs-snapshot.hook
[Trigger]
Type = Package
Operation = Upgrade
Operation = Install
Operation = Remove
Target = *

[Action]
Description = Btrfs-снапшот перед обновлением
When = PreTransaction
Exec = /usr/local/bin/btrfs-snapshot-hook.sh</code></pre>

<h3>Скрипт /usr/local/bin/btrfs-snapshot-hook.sh</h3>

<pre><code>#!/bin/bash
TIMESTAMP=$(date +%Y%m%d-%H%M%S)
SNAP_NAME="before-upgrade-${TIMESTAMP}"

if findmnt -n -o FSTYPE -T / | grep -q btrfs; then
    mkdir -p /.snapshots
    btrfs subvolume snapshot / /.snapshots/"$SNAP_NAME" 2&gt;/dev/null
    echo "Снапшот создан: $SNAP_NAME"
fi</code></pre>

<pre><code>sudo chmod +x /usr/local/bin/btrfs-snapshot-hook.sh</code></pre>

<h2>Сравнение инструментов</h2>

<ul>
 <li>Timeshift, Btrfs, ext4 и XFS, низкая сложность, GUI и командная строка</li>
 <li>Snapper, нативный Btrfs, средняя сложность, таймер и хуки</li>
 <li>Ручной Btrfs-снапшот, только Btrfs, средняя сложность, через хуки pacman</li>
</ul>

<h2>Частые вопросы</h2>

<h3>Как удалить старые снапшоты и освободить место?</h3>

<pre><code># Snapper
sudo snapper -c root list
sudo snapper -c root delete 1 2 3 4 5

# Ручные Btrfs-снапшоты
sudo btrfs subvolume delete /.snapshots/старый-снапшот</code></pre>

<h3>Снапшот не создается, в чем причина?</h3>

<ul>
 <li>Нет свободного места на диске</li>
 <li>Неправильно настроены подтома</li>
 <li>Ошибки прав доступа</li>
</ul>

<h3>Можно ли удалять снапшоты, когда система работает?</h3>

<p>Да, но лучше оставить последние три-пять штук на случай аварийного отката.</p>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.archlinux.org/title/Timeshift">ArchWiki: Timeshift</a>, официальная документация</li>
 <li><a href="https://wiki.archlinux.org/title/Snapper">ArchWiki: Snapper</a>, настройка для Btrfs</li>
 <li><a href="https://btrfs.readthedocs.io/">Btrfs documentation</a>, работа со снапшотами</li>
</ul>

<h2>Заключение</h2>

<p>Делать снапшот перед обновлением, это дешевая страховка, которая спасает кучу времени и нервов. Выберите инструмент, который вам комфортнее:</p>

<ul>
 <li>Для быстрого старта, Timeshift, простой интерфейс</li>
 <li>Для интеграции с Arch и Btrfs, Snapper, нативный инструмент</li>
 <li>Для минимализма, собственный pacman hook с Btrfs-снапшотом</li>
</ul>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/pacman-paket-rollback">Статья про откат пакетов</a></small></p>
