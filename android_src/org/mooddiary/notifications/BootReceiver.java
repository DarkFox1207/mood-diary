
package org.mooddiary.notifications;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

/**
 * Восстанавливает расписание напоминаний после перезагрузки.
 */
public class BootReceiver extends BroadcastReceiver {

    @Override
    public void onReceive(Context context, Intent intent) {

        if (Intent.ACTION_BOOT_COMPLETED.equals(intent.getAction())) {

            // Восстанавливаем следующее напоминание
            ReminderScheduler.scheduleNext(context);
        }
    }
}
