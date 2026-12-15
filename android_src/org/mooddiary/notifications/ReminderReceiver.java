
package org.mooddiary.notifications;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.os.Build;

import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/**
 * Обрабатывает наступление времени напоминания.
 */
public class ReminderReceiver extends BroadcastReceiver {

    private static final String CHANNEL_ID = "mood_diary_reminders";
    private static final int NOTIFICATION_ID = 1502;

    @Override
    public void onReceive(Context context, Intent intent) {

        SharedPreferences prefs = context.getSharedPreferences(
                ReminderScheduler.PREFS_NAME,
                Context.MODE_PRIVATE
        );

        // Проверяем, включены ли напоминания
        if (!prefs.getBoolean(ReminderScheduler.KEY_ENABLED, false)) {
            return;
        }

        // Проверяем наличие записи за сегодняшний день
        String today = ReminderScheduler.getTodayDate();

        String entryDate = prefs.getString(
                ReminderScheduler.KEY_ENTRY_DATE,
                ""
        );

        if (!today.equals(entryDate)) {
            showNotification(context);
        }

        // Планируем следующее напоминание
        ReminderScheduler.scheduleNext(context);
    }

    /**
     * Создаёт и показывает системное уведомление.
     */
    private void showNotification(Context context) {

        NotificationManager manager =
                (NotificationManager) context.getSystemService(
                        Context.NOTIFICATION_SERVICE
                );

        if (manager == null) {
            return;
        }

        // Android 8.0 и новее требует канал уведомлений
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {

            NotificationChannel channel = new NotificationChannel(
                    CHANNEL_ID,
                    "Напоминания дневника",
                    NotificationManager.IMPORTANCE_DEFAULT
            );

            channel.setDescription(
                    "Ежедневные напоминания о записи настроения"
            );

            manager.createNotificationChannel(channel);
        }

        // Проверяем разрешение на показ уведомлений
        if (Build.VERSION.SDK_INT >= 33
                && context.checkSelfPermission(
                        android.Manifest.permission.POST_NOTIFICATIONS
                ) != PackageManager.PERMISSION_GRANTED) {
            return;
        }

        Intent launchIntent = context.getPackageManager()
                .getLaunchIntentForPackage(context.getPackageName());

        PendingIntent contentIntent = null;

        if (launchIntent != null) {
            launchIntent.addFlags(
                    Intent.FLAG_ACTIVITY_NEW_TASK
                            | Intent.FLAG_ACTIVITY_CLEAR_TOP
            );

            contentIntent = PendingIntent.getActivity(
                    context,
                    1503,
                    launchIntent,
                    PendingIntent.FLAG_UPDATE_CURRENT
                            | PendingIntent.FLAG_IMMUTABLE
            );
        }

        Notification.Builder builder;

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            builder = new Notification.Builder(context, CHANNEL_ID);
        } else {
            builder = new Notification.Builder(context);
            builder.setPriority(Notification.PRIORITY_DEFAULT);
        }

        builder.setSmallIcon(context.getApplicationInfo().icon)
                .setContentTitle("Дневник настроения")
                .setContentText(
                        "Не забудь записать своё настроение за сегодня!"
                )
                .setStyle(
                        new Notification.BigTextStyle().bigText(
                                "Не забудь записать своё настроение за сегодня!"
                        )
                )
                .setAutoCancel(true);

        if (contentIntent != null) {
            builder.setContentIntent(contentIntent);
        }

        manager.notify(
                NOTIFICATION_ID,
                builder.build()
        );
    }
}
