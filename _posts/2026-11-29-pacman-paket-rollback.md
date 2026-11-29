---
layout: post
title: "Откат одного пакета в Arch: примеры и способы"
description: "Как откатить pacman-пакет в Arch Linux: откат версии, работа с DKMS, NVIDIA, Mesa, WirePlumber и kernel"
date: 2026-11-29 00:00:00 +0300
permalink: /pacman-paket-rollback
categories:
  - linux
  - arch linux
  - system
tags:
  - arch-linux
  - pacman
  - rollback
  - nvidia
  - mesa
---
<p>Когда вы выполняете <code>sudo pacman -Syu</code> и что-то ломается — драйвер, библиотека или сам про системы — первый impulse — это откатить problem-пакет на предыдущую версию. В Arch это возможно несколькими способами, и в этом гайде мы разберем самые частые кейсы: NVIDIA, Mesa, WirePlumber и ядро.</p>

<h2>Зачем может понадобиться откат пакета</h2>

<p>После обновления могут сломаться:</p>

<ul>
 <li>Драйверы NVIDIA (чистый экран, не запускается Xorg)</li>
 <li>Mesa (ускорение GPU перестает работать)</li>
 <li>WirePlumber (пропадает звук после <code>-Syu</code>)</li>
 <li>Ядро Linux (падение системы, зависание при загрузке)</li>
</ul>

<h2>Способ 1: Pacman cache — самый простой</h2>

<p>Pacman сохраняет скачанные пакеты в кэше <code>/var/cache/pacman/pkg/</code>. Если место не очищено, можно просто установить старую версию:</p>

<pre><code># Посмотрим доступные версии в кэше
pacman -Qs linux-5.15 | head -5

# Установим конкретную версию из кэша
pacman -U /var/cache/pacman/pkg/linux-5.15.87-1-x86_64.pkg.tar.zst

# Обновим initramfs после отката ядра
mkinitcpio -P</code></pre>

<p>Важно: после отката ядра обязательно пересоберите initramfs, иначе система может не загрузиться.</p>

<h2>Способ 2: Pacman cache с параметром <code>-U</code> и history</h2>

<p>Если кэш чистили, можно воспользоваться историей pacman:</p>

<pre><code># Покажем историю транзакций с пакетом
pacman -Qk linux | head -5

# Или поиск в журнале
grep linux /var/log/pacman.log | tail -20</code></pre>

<p>Последние записи в <code>/var/log/pacman.log</code> покажут, какие версии пакетов были установлены, и их можно будет скачать с архива или из бэкапа.</p>

<h2>Способ 3: Использование <code>pacman -Su</code> (только необходимые)</h2>

<p>Команда <code>pacman -Su</code> обновляет только те пакеты, у которых есть новые версии, не затрагивая остальные. Это можно использовать для частичного обновления, но с осторожностью — рекомендуется игнорировать проблемные репозитории:</p>

<pre><code># Обновить только 'core' и 'extra', оставить extra-testing fuera
pacman -Syu --ignore nvidia-utils --ignore linux</code></pre>

<h2>Частые вопросы</h2>

<h3>Как откатить NVIDIA-драйвер?</h3>
<p>NVIDIA имеет свои пакеты в AUR и репозиториях. Откат делается так:</p>

<pre><code># Список установленных версий NVIDIA
pacman -Qs nvidia

# Откат на конкретную версию
pacman -U /путь/к/пакету/nvidia-535xx-535.133.01-1-x86_64.pkg.tar.zst</code></pre>

<h3>Как откатить kernel и сохранить работающий драйвер?</h3>
<p>Оставьте старое ядро в загрузчике GRUB. Оно появится в меню автоматически. Выберите его при перезагрузке, а затем обновите initramfs для нового ядра по желанию.</p>

<h3>Можно ли откатить WirePlumber?</h3>
<p>Да,WirePlumber обновляется через [extra]. Посмотрите историю и установите старую версию:</p>

<pre><code>pacman -U /var/cache/pacman/pkg/wireplumber-0.4.11-1-x86_64.pkg.tar.zst</code></pre>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.archlinux.org/title/Pacman">ArchWiki: Pacman</a> — официальная документация</li>
 <li><a href="https://wiki.archlinux.org/title/NVIDIA">ArchWiki: NVIDIA</a> — настройка и откат драйверов</li>
 <li><a href="https://bbs.archlinux.org/">Arch Linux Forums</a> — обсуждения проблем после обновлений</li>
</ul>

<h2>Заключение</h2>

<p>Откат пакета в Arch Linux — задача повторяемая, но требующая внимания. Всегда сохраняйте кэш pacman (<code>PacmanCache</code>) или делайте снэпшоты перед крупными обновлениями. В идеале используйте <code>timeshift</code> или <code>btrfs</code> снапшоты, чтобы можно было мгновенно вернуться к рабочему состоянию системы.</p>

<hr>

<p><small>Эта статья является частью серии по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/2026-10-16-vosstanovlenie-grub-posle-obnovleniya-povtornoe-gnezdo.md">Статья про восстановление GRUB</a></small></p>
