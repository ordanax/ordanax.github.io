---
layout: post
title: "Первая загрузка после сбоя: алгоритм действий"
description: "Что делать при первой загрузке после сбоя системы: fsck, journalctl, диагностика дисков, восстановление загрузчика и возвращение к работе"
date: 2026-11-29 00:00:00 +0300
permalink: /first-boot-after-fail
categories:
  - linux
  - arch linux
  - system
tags:
  - arch-linux
  - fsck
  - journalctl
  - recovery
  - boot
---
<p>Система не грузится, появляется emergency shell или черный экран? Первая загрузка после сбоя — самый стрессовый момент, но есть четкий алгоритм действий. В этом гайде мы разберем, с чего начать диагностику и как быстро восстановить систему.</p>

<h2>Ситуации первой загрузки после сбоя</h2>

<p>Частые сценарии, с которыми вы можете столкнуться:</p>

<ul>
 <li><strong>Emergency shell</strong> — система не может найти корневой раздел</li>
 <li><strong>GRUB rescue</strong> — загрузчик поврежден</li>
 <li><strong>Черный экран</strong> — проблемы с видеодрайверами или Xorg</li>
 <li><strong>Kernel panic</strong> — ядро перестало работать</li>
</ul>

<h2>Шаг 1: Определить тип поломки</h2>

<p>Посмотрите на экран внимательно: какой сообжени появляется?</p>

<pre><code># Тип 1: Emergency mode
Press Ctrl+D to continue.
Root device is either not present or unavailable.

# Тип 2: GRUB>
grub rescue>_

# Тип 3: Kernel panic
[  OK  ] Reached target Emergency Mode.
Panicked in ext4 filesystem code:
```

<h2>Шаг 2: Диагностика дисков (fsck)</h2>

<p>Если система не грузит корневой раздел, возможно, файловая система повреждена.</p>

<pre><code># Проверка файловой системы Btrfs
sudo fsck.btrfs -B /dev/sdaX

# Проверка файловой системы ext4
sudo fsck.ext4 -f /dev/sdaX

# В恢复模式 (GRUB → Troubleshooting → Advanced → Root shell)
# Затем выполнить команды проверки</code></pre>

<h3>Пример проверки и исправления</h3>

<pre><code># В режиме корневого шелла
fsck /dev/sda2
# Если спросит вопросы, отвечаем "yes" или "auto"
y

# После проверки перезагружаемся
exit
reboot</code></pre>

<h2>Шаг 3: Проверка журналов (journalctl)</h2>

<p>Если система грузится хотя бы частично,journalctl поможет найти причину:</p>

<pre><code># Показать логи текущей загрузки
journalctl -b -1

# Показать логи с начала текущего бут-цикла
journalctl -b

# Фильтровать по ключевым словам
journalctl -b | grep -i "error\|fail\|panic"

# Показать логи с конкретной даты
journalctl --since "2026-11-20 00:00:00"</code></pre>

<h2>Шаг 4: Восстановление загрузчика GRUB</h2>

<p>Если GRUB поврежден или отсутствует, его можно переустановить:</p>

<pre><code># В режиме корневого шелла (из GRUB rescue или live USB)

# Определить корневой раздел
ls
ls /

# Установить grub
grub-install /dev/sda
grub-mkconfig -o /boot/grub/grub.cfg

# Перезагрузиться
exit
reboot</code></pre>

<h2>Шаг 5: Возвращение к рабочему состоянию</h2>

<pre><code># Если помогает откат ядра (выбрать старое в GRUB)
# Если помогает fsck — система должна загрузиться

# Если ничего не помогает — восстановление из снапшота
# Btrfs: sudo btrfs subvolume snapshot @_before-broken /@_recovery
# Timeshift: выбрать прошлый снапшот в меню восстановления</code></pre>

<h2>Полезные команды для аварийного режима</h2>

<ul>
 <li><code>lsblk</code> — список блоковых устройств</li>
 <li><code>mount</code> — список примонтированных файловых систем</li>
 <li><code>swapon -a</code> — включить своп-файлы</li>
 <li><code>exit</code> — продолжить загрузку (иногда помогает)</li>
</ul>

<h2>Профилактика</h2>

<ul>
 <li>Всегда делайте снапшоты Btrfs/<code>timeshift</code> перед обновлениями</li>
 <li>Не отключайте ноутбук во время обновления pacman</li>
 <li>Храните важные настройки в /etc в синхронизации (git, tar-бэкапы)</li>
</ul>

<h2>Заключение</h2>

<p>Первая загрузка после сбоя — всегда стресс, но алгоритм действий помогает справиться:</p>

<ol>
 <li>Определить тип ошибки (emergency, GRUB, kernel panic)</li>
 <li>Проверить файловую систему (fsck)</li>
 <li>Посмотреть логи (journalctl -b -1)</li>
 <li>Восстановить загрузчик (grub-install, grub-mkconfig)</li>
 <li>Восстановить из снапшота (если нужно)</li>
</ol>

<p><small>Эта статья является частью серии по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/2026-11-29-etc-recovery.md">Статья про восстановление /etc</a></small></p>
