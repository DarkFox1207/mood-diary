
package org.mooddiary.notifications;

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;

import java.util.Calendar;

/**
 * Управляет расписанием ежедневных напоминаний.
 */
public class ReminderScheduler {

    public static final String PREFS_NAME = "mood_diary_reminders";

    public static final String KEY_ENABLED = "reminder_enabled";
    public static final String KEY_TIME = "reminder_time";
    public static final String KEY_ENTRY_DATE = "entry_date";

    private static final int REQUEST_CODE = 1501;

    /**
     * Сохраняет актуальные настройки и обновляет расписание.
     */
    public static void sync(
            Context context,
            boolean enabled,
            String reminderTime,
            boolean hasEntryToday
    ) {
        SharedPreferences prefs = context.getSharedPreferences(
                PREFS_NAME,
                Context.MODE_PRIVATE
        );

        String today = getTodayDate();

        prefs.edit()
                .putBoolean(KEY_ENABLED, enabled)
                .putString(KEY_TIME, reminderTime)
                .putString(
                        KEY_ENTRY_DATE,
                        hasEntryToday ? today : ""
                )
                .apply();

        if (enabled) {
            scheduleNext(context);
        } else {
            cancel(context);
        }
    }

    /**
     * Проверяет доступ к точным будильникам.
     */
    public static boolean canScheduleExact(Context context) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            AlarmManager alarmManager =
                    (AlarmManager) context.getSystemService(
                            Context.ALARM_SERVICE
                    );

            return alarmManager != null
                    && alarmManager.canScheduleExactAlarms();
        }

        return true;
    }

    /**
     * Открывает системные настройки точных будильников.
     */
    public static void openExactAlarmSettings(Context context) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            Intent intent = new Intent(
                    Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM,
                    Uri.parse("package:" + context.getPackageName())
            );

            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            context.startActivity(intent);
        }
    }

    /**
     * Планирует следующее ежедневное напоминание.
     */
    public static void scheduleNext(Context context) {
        SharedPreferences prefs = context.getSharedPreferences(
                PREFS_NAME,
                Context.MODE_PRIVATE
        );

        if (!prefs.getBoolean(KEY_ENABLED, false)) {
            cancel(context);
            return;
        }

        String reminderTime = prefs.getString(KEY_TIME, "20:00");

        try {
            String[] parts = reminderTime.split(":");

            int hour = Integer.parseInt(parts[0]);
            int minute = Integer.parseInt(parts[1]);

            Calendar calendar = Calendar.getInstance();

            calendar.set(Calendar.HOUR_OF_DAY, hour);
            calendar.set(Calendar.MINUTE, minute);
            calendar.set(Calendar.SECOND, 0);
            calendar.set(Calendar.MILLISECOND, 0);

            if (calendar.getTimeInMillis() <= System.currentTimeMillis()) {
                calendar.add(Calendar.DAY_OF_YEAR, 1);
            }

            Intent intent = new Intent(
                    context,
                    ReminderReceiver.class
            );

            PendingIntent pendingIntent = PendingIntent.getBroadcast(
                    context,
                    REQUEST_CODE,
                    intent,
                    PendingIntent.FLAG_UPDATE_CURRENT
                            | PendingIntent.FLAG_IMMUTABLE
            );

            AlarmManager alarmManager =
                    (AlarmManager) context.getSystemService(
                            Context.ALARM_SERVICE
                    );

            if (alarmManager == null) {
                return;
            }

            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S
                        && !alarmManager.canScheduleExactAlarms()) {
                return;
            }

            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                alarmManager.setExactAndAllowWhileIdle(
                        AlarmManager.RTC_WAKEUP,
                        calendar.getTimeInMillis(),
                        pendingIntent
                );
            } else {
                alarmManager.setExact(
                        AlarmManager.RTC_WAKEUP,
                        calendar.getTimeInMillis(),
                        pendingIntent
                );
            }

        } catch (Exception exception) {
            cancel(context);
        }
    }

    /**
     * Отменяет запланированное напоминание.
     */
    public static void cancel(Context context) {
        Intent intent = new Intent(
                context,
                ReminderReceiver.class
        );

        PendingIntent pendingIntent = PendingIntent.getBroadcast(
                context,
                REQUEST_CODE,
                intent,
                PendingIntent.FLAG_UPDATE_CURRENT
                        | PendingIntent.FLAG_IMMUTABLE
        );

        AlarmManager alarmManager =
                (AlarmManager) context.getSystemService(
                        Context.ALARM_SERVICE
                );

        if (alarmManager != null) {
            alarmManager.cancel(pendingIntent);
        }
    }

    /**
     * Возвращает текущую дату в формате yyyy-MM-dd.
     */
    public static String getTodayDate() {
        java.text.SimpleDateFormat formatter =
                new java.text.SimpleDateFormat(
                        "yyyy-MM-dd",
                        java.util.Locale.US
                );

        return formatter.format(new java.util.Date());
    }
}
