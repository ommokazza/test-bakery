/*
 * 모바일 메뉴 접기·펼치기와 드롭다운 — jQuery 1.12 · bootstrap.js 3.3.7 을 대신한다.
 * 마크업은 그대로다: data-toggle="collapse" + data-target, data-toggle="dropdown".
 * 클래스 이름(.collapse .collapsing .in .collapsed .open)도 bootstrap.css 3 의 것을 그대로 쓴다.
 */
(function () {
    'use strict';

    function setExpanded(element, expanded) {
        element.setAttribute('aria-expanded', expanded ? 'true' : 'false');
    }

    // 전환이 끝나면 callback 을 부른다. transitionend 가 오지 않을 때를 대비해 시간 제한을 둔다(bootstrap 은 350ms).
    function afterTransition(element, callback) {
        var finished = false;
        function finish() {
            if (finished) { return; }
            finished = true;
            element.removeEventListener('transitionend', onEnd);
            callback();
        }
        function onEnd(event) {
            if (event.target === element) { finish(); }
        }
        element.addEventListener('transitionend', onEnd);
        window.setTimeout(finish, 350 + 50);
    }

    // ---- 접기·펼치기 (data-toggle="collapse") ----
    function toggleCollapse(trigger) {
        var selector = trigger.getAttribute('data-target') || trigger.getAttribute('href');
        var target = selector && document.querySelector(selector);
        if (!target || target.classList.contains('collapsing')) { return; }

        if (!target.classList.contains('in')) {
            // 펼친다
            target.classList.remove('collapse');
            target.classList.add('collapsing');
            target.style.height = '0px';
            trigger.classList.remove('collapsed');
            setExpanded(trigger, true);
            setExpanded(target, true);
            target.offsetHeight; // 높이 0 을 먼저 그려야 전환이 일어난다
            target.style.height = target.scrollHeight + 'px';
            afterTransition(target, function () {
                target.classList.remove('collapsing');
                target.classList.add('collapse', 'in');
                target.style.height = '';
            });
        } else {
            // 접는다
            target.style.height = target.getBoundingClientRect().height + 'px';
            target.offsetHeight;
            target.classList.add('collapsing');
            target.classList.remove('collapse', 'in');
            target.style.height = '0px';
            trigger.classList.add('collapsed');
            setExpanded(trigger, false);
            setExpanded(target, false);
            afterTransition(target, function () {
                target.classList.remove('collapsing');
                target.classList.add('collapse');
                target.style.height = '';
            });
        }
    }

    // ---- 드롭다운 (data-toggle="dropdown") ----
    function closeDropdowns() {
        var toggles = document.querySelectorAll('[data-toggle="dropdown"]');
        for (var i = 0; i < toggles.length; i++) {
            var parent = toggles[i].parentNode;
            if (parent.classList.contains('open')) {
                parent.classList.remove('open');
                setExpanded(toggles[i], false);
            }
        }
    }

    function toggleDropdown(toggle) {
        var parent = toggle.parentNode;
        var wasOpen = parent.classList.contains('open');
        closeDropdowns();
        if (!wasOpen) {
            parent.classList.add('open');
            setExpanded(toggle, true);
        }
    }

    document.addEventListener('click', function (event) {
        var target = event.target;
        if (!(target instanceof Element)) { return; }

        var collapseTrigger = target.closest('[data-toggle="collapse"]');
        if (collapseTrigger) {
            if (collapseTrigger.tagName === 'A') { event.preventDefault(); }
            toggleCollapse(collapseTrigger);
            return;
        }

        var dropdownToggle = target.closest('[data-toggle="dropdown"]');
        if (dropdownToggle) {
            event.preventDefault();
            toggleDropdown(dropdownToggle);
            return;
        }

        closeDropdowns(); // 다른 곳을 누르면 열린 드롭다운을 닫는다
    });

    // bootstrap.js 처럼 포커스가 드롭다운(토글이나 메뉴) 안에 있을 때만 Esc 로 닫는다
    document.addEventListener('keydown', function (event) {
        if (event.key !== 'Escape') { return; }
        var target = event.target;
        if (target instanceof Element && target.closest('[data-toggle="dropdown"], .dropdown-menu')) {
            closeDropdowns();
        }
    });
})();
