package io.github.simonhalvdansson.flux

import android.app.job.JobInfo
import android.app.job.JobScheduler
import android.content.ComponentName
import android.content.Context
import android.util.Log

/** Schedules the job that updates prices in the background. */
object PriceUpdateScheduler {
    const private val TAG: String = "PriceUpdateScheduler"
    const private val JOB_ID: Int = 1001

    /** Schedule the background job to run periodically (e.g. every hour). */
    @JvmStatic
    fun schedulePriceUpdateJob(context: Context) {
        val component = ComponentName(context, PriceUpdateJobService::class.java)

        val job: JobInfo =
            JobInfo.Builder(JOB_ID, component)
                .setPeriodic(60 * 60 * 1000)
                .setRequiredNetworkType(JobInfo.NETWORK_TYPE_ANY)
                .setPersisted(true)
                .build()

        val scheduler: JobScheduler =
            (context.getSystemService(Context.JOB_SCHEDULER_SERVICE) as JobScheduler)
        if (job.equals(scheduler.getPendingJob(JOB_ID))) {
            return
        }
        val result: Int = scheduler.schedule(job)
        if (result == JobScheduler.RESULT_SUCCESS) {
            Log.d(TAG, "Job scheduled successfully")
        } else {
            Log.w(TAG, "Job scheduling failed")
        }
    }

    @JvmStatic
    fun cancelPriceUpdateJob(context: Context) {
        val scheduler: JobScheduler =
            (context.getSystemService(Context.JOB_SCHEDULER_SERVICE) as JobScheduler)
        scheduler.cancel(JOB_ID)
        Log.d(TAG, "Job canceled")
    }
}
