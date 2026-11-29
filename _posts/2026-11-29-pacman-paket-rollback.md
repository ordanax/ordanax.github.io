---
layout: post
title: "Откат одного пакета в Arch: примеры и способы"
description: "Как откатить пакет в Arch Linux: кэш pacman, NVIDIA, Mesa, WirePlumber и старое ядро"
date: 2026-11-29 20:13:23 +0300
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
<p>Когда после <code>sudo pacman -Syu</code> что-то ломается, первое, что приходит в голову, это откатить проблемный пакет на предыдущую версию. В Arch это делается несколькими способами, и в этом гайде разобраны частые кейсы: NVIDIA, Mesa, WirePlumber и старое ядро.</p>

<h2>Зачем может понадобиться откат пакета</h2>

<p>После обновления могут сломаться:</p>

<ul>
 <li>Драйверы NVIDIA, чистый экран, не запускается Xorg</li>
 <li>Mesa, ускорение видеокарты перестает работать</li>
 <li>WirePlumber, пропадает звук после <code>-Syu</code></li>
 <li>Ядро Linux, падение системы, зависание при загрузке</li>
</ul>

<h2>Способ 1: кэш pacman, самый простой</h2>

<p>Pacman сохраняет скачанные пакеты в кэше <code>/var/cache/pacman/pkg/</code>. Если место не очищено, можно просто установить старую версию:</p>

<pre><code># Посмотрим доступные версии в кэше
pacman -Qs linux | head -5

# Установим конкретную версию из кэша
pacman -U /var/cache/pacman/pkg/linux-5.15.87-1-x86_64.pkg.tar.zst

# Обновим initramfs после отката ядра
mkinitcpio -P</code></pre>

<p>Важно: после отката ядра обязательно пересоберите initramfs, иначе система может не загрузиться.</p>

<h2>Способ 2: кэш pacman с параметром <code>-U</code> и журнал транзакций</h2>

<p>Если кэш чистили, можно воспользоваться историей pacman:</p>

<pre><code># Покажем историю транзакций с пакетом
pacman -Qk linux | head -5

# Или поиск в журнале
grep linux /var/log/pacman.log | tail -20</code></pre>

<p>Последние записи в <code>/var/log/pacman.log</code> покажут, какие версии пакетов были установлены, и их можно будет скачать из архива или из бэкапа.</p>

<h2>Способ 3: точечное обновление <code>pacman -Su</code></h2>

<p>Команда <code>pacman -Su</code> обновляет только те пакеты, у которых есть новые версии, не затрагивая остальные. Это можно использовать для частичного обновления, но с осторожностью: рекомендуется игнорировать проблемные репозитории:</p>

<pre><code># Обновить всё, кроме nvidia-utils и linux
pacman -Syu --ignore nvidia-utils --ignore linux</code></pre>

<h2>Частые вопросы</h2>

<h3>Как откатить NVIDIA-драйвер?</h3>
<p>Пакеты NVIDIA есть в AUR и репозиториях. Откат делается так:</p>

<pre><code># Список установленных версий NVIDIA
pacman -Qs nvidia

# Откат на конкретную версию
pacman -U /var/cache/pacman/pkg/nvidia-535.133.01-1-x86_64.pkg.tar.zst</code></pre>

<h3>Как откатить старое ядро и сохранить работающий драйвер?</h3>
<p>Оставьте старое ядро в загрузчике GRUB. Оно появится в меню автоматически. Выберите его при перезагрузке, а затем обновите initramfs для нового ядра по желанию.</p>

<h3>Можно ли откатить WirePlumber?</h3>
<p>Да, WirePlumber обновляется через репозиторий extra. Посмотрите историю и установите старую версию:</p>

<pre><code>pacman -U /var/cache/pacman/pkg/wireplumber-0.4.11-1-x86_64.pkg.tar.zst</code></pre>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.archlinux.org/title/Pacman">ArchWiki: Pacman</a>, официальная документация</li>
 <li><a href="https://wiki.archlinux.org/title/NVIDIA">ArchWiki: NVIDIA</a>, настройка и откат драйверов</li>
 <li><a href="https://bbs.archlinux.org/">Arch Linux Forums</a>, обсуждения проблем после обновлений</li>
</ul>

<h2>Заключение</h2>

<p>Откат пакета в Arch Linux задача повторяемая, но требующая внимания. Всегда сохраняйте кэш pacman или делайте снэпшоты перед крупными обновлениями. В идеале используйте timeshift или btrfs, чтобы можно было мгновенно вернуться к рабочему состоянию системы.</p>

<hr>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/vosstanovlenie-grub-posle-obnovleniya-povtornoe-gnezdo">Статья про восстановление GRUB</a></small></p>
