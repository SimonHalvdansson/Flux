package io.github.simonhalvdansson.flux;

import android.app.job.JobInfo;
import android.app.job.JobScheduler;
import android.content.ComponentName;
import android.content.Context;
import android.util.Log;

/**
 * Schedules the job that updates prices in the background.
 */
public class PriceUpdateScheduler {

    private static final String TAG = "PriceUpdateScheduler";
    private static final int JOB_ID = 1001;

    /**
     * Schedule the background job to run periodically (e.g. every hour).
     */
    public static void schedulePriceUpdateJob(Context context) {
        ComponentName component = new ComponentName(context, PriceUpdateJobService.class);

        JobInfo job = new JobInfo.Builder(JOB_ID, component)
                .setPeriodic(60 * 60 * 1000)
                .setRequiredNetworkType(JobInfo.NETWORK_TYPE_ANY)
                .setPersisted(true)
                .build();

        JobScheduler scheduler = (JobScheduler) context.getSystemService(Context.JOB_SCHEDULER_SERVICE);
        if (job.equals(scheduler.getPendingJob(JOB_ID))) {
            return;
        }
        int result = scheduler.schedule(job);
        if (result == JobScheduler.RESULT_SUCCESS) {
            Log.d(TAG, "Job scheduled successfully");
        } else {
            Log.w(TAG, "Job scheduling failed");
        }
    }

    public static void cancelPriceUpdateJob(Context context) {
        JobScheduler scheduler = (JobScheduler) context.getSystemService(Context.JOB_SCHEDULER_SERVICE);
        scheduler.cancel(JOB_ID);
        Log.d(TAG, "Job canceled");
    }
}

