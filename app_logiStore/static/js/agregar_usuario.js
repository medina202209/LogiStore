// JavaScript para validar que las contraseñas coincidan
    document.querySelector('form').addEventListener('submit', function(e) {
    const password = document.getElementById('password').value;
    const confirm = document.getElementById('confirm_password').value;
    const errorDiv = document.getElementById('password-error');

    if (password !== confirm) {
        e.preventDefault();
    errorDiv.textContent = 'Las contraseñas no coinciden.';
    errorDiv.style.display = 'block';
    document.getElementById('confirm_password').focus();
    } else {
        errorDiv.style.display = 'none';
    }
});