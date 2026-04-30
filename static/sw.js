self.addEventListener('push', function(event) {
    let data = {};
    if (event.data) {
        data = event.data.json();
    }
    
    const title = data.title || 'Yangi xabar';
    const options = {
        body: data.body || 'Sizga yangi xabar keldi',
        icon: '/static/favicon.ico', // agar bo'lsa
        badge: '/static/favicon.ico',
        data: {
            url: data.url || '/'
        }
    };

    event.waitUntil(
        self.registration.showNotification(title, options)
    );
});

self.addEventListener('notificationclick', function(event) {
    event.notification.close();
    event.waitUntil(
        clients.openWindow(event.notification.data.url)
    );
});
