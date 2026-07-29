// Push notification subscription management
let pushSubscription = null;

// Check if push notifications are supported
function isPushSupported() {
    return 'serviceWorker' in navigator && 'PushManager' in window;
}

// Register service worker and subscribe to push notifications
async function suscribirPunto(puntoId) {
    if (!isPushSupported()) {
        alert('Tu navegador no soporta notificaciones push');
        return;
    }

    try {
        // Request notification permission
        const permission = await Notification.requestPermission();
        if (permission !== 'granted') {
            alert('Permiso de notificaciones denegado');
            return;
        }

        // Register service worker
        const registration = await navigator.serviceWorker.register('/static/js/service-worker.js');
        console.log('Service Worker registrado');

        // Subscribe to push
        const subscription = await registration.pushManager.subscribe({
            userVisibleOnly: true,
            applicationServerKey: urlBase64ToUint8Array('YOUR_VAPID_PUBLIC_KEY_HERE')
        });

        pushSubscription = subscription;

        // Send subscription to server
        const formData = new FormData();
        formData.append('subscription', JSON.stringify(subscription.toJSON()));

        const response = await fetch(`/punto/${puntoId}/suscribir/`, {
            method: 'POST',
            body: formData,
            headers: {
                'X-CSRFToken': getCookie('csrftoken')
            }
        });

        const data = await response.json();
        if (data.success) {
            alert('Suscripción registrada correctamente');
            updateSubscribeButton(true);
        } else {
            alert('Error al suscribir: ' + data.mensaje);
        }
    } catch (error) {
        console.error('Error al suscribir:', error);
        alert('Error al suscribir: ' + error.message);
    }
}

async function desuscribirPunto(puntoId) {
    if (!pushSubscription) {
        alert('No hay suscripción activa');
        return;
    }

    try {
        // Send unsubscribe request to server
        const formData = new FormData();
        formData.append('subscription', JSON.stringify(pushSubscription.toJSON()));

        const response = await fetch(`/punto/${puntoId}/desuscribir/`, {
            method: 'POST',
            body: formData,
            headers: {
                'X-CSRFToken': getCookie('csrftoken')
            }
        });

        const data = await response.json();
        if (data.success) {
            // Unsubscribe from push
            await pushSubscription.unsubscribe();
            pushSubscription = null;
            alert('Suscripción cancelada correctamente');
            updateSubscribeButton(false);
        } else {
            alert('Error al desuscribir: ' + data.mensaje);
        }
    } catch (error) {
        console.error('Error al desuscribir:', error);
        alert('Error al desuscribir: ' + error.message);
    }
}

function updateSubscribeButton(isSubscribed) {
    const button = document.getElementById('subscribe-button');
    if (button) {
        if (isSubscribed) {
            button.textContent = 'Cancelar alertas';
            button.classList.remove('bg-blue-600', 'hover:bg-blue-700');
            button.classList.add('bg-red-600', 'hover:bg-red-700');
            button.onclick = () => desuscribirPunto(button.dataset.puntoId);
        } else {
            button.textContent = 'Recibir alertas de este punto';
            button.classList.remove('bg-red-600', 'hover:bg-red-700');
            button.classList.add('bg-blue-600', 'hover:bg-blue-700');
            button.onclick = () => suscribirPunto(button.dataset.puntoId);
        }
    }
}

// Helper function to convert VAPID key
function urlBase64ToUint8Array(base64String) {
    const padding = '='.repeat((4 - base64String.length % 4) % 4);
    const base64 = (base64String + padding).replace(/-/g, '+').replace(/_/g, '/');
    const rawData = window.atob(base64);
    const outputArray = new Uint8Array(rawData.length);
    for (let i = 0; i < rawData.length; ++i) {
        outputArray[i] = rawData.charCodeAt(i);
    }
    return outputArray;
}

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Check subscription status on page load
async function checkSubscriptionStatus(puntoId) {
    if (!isPushSupported()) {
        return;
    }

    try {
        const registration = await navigator.serviceWorker.getRegistration();
        if (registration) {
            const subscription = await registration.pushManager.getSubscription();
            if (subscription) {
                pushSubscription = subscription;
                updateSubscribeButton(true);
            }
        }
    } catch (error) {
        console.error('Error al verificar suscripción:', error);
    }
}
