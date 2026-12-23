document.querySelectorAll('.rafk-kit').forEach(function (kit) {
	var casillas = [].slice.call(kit.querySelectorAll('input'));
	var boton = kit.querySelector('.rafk-boton');
	kit.addEventListener('change', function () {
		var dentro = casillas.filter(function (c) { return c.checked; });
		var total = dentro.reduce(function (s, c) { return s + Number(c.dataset.p); }, 0);
		var q = new URLSearchParams({ AssociateTag: kit.closest('.rafk').dataset.tag });
		dentro.forEach(function (c, i) {
			q.set('ASIN.' + (i + 1), c.value);
			q.set('Quantity.' + (i + 1), '1');
		});
		kit.querySelector('.rafk-n').textContent = dentro.length + ' de ' + casillas.length + ' productos';
		kit.querySelector('.rafk-total').textContent = (total / 100).toLocaleString('es-ES', { minimumFractionDigits: 2 }) + ' €';
		boton.href = 'https://www.amazon.es/gp/aws/cart/add.html?' + q;
		if (dentro.length) boton.removeAttribute('aria-disabled'); else boton.setAttribute('aria-disabled', 'true');
	});
});
