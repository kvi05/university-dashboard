package com.example.recordslistsample

import androidx.room.*
import android.content.Context
import androidx.room.RoomDatabase

@Database(
    entities = [DataRecord::class],
    version = 1,  // Начальная версия
    exportSchema = true
)
abstract class AppDatabase : RoomDatabase() {

    abstract fun gameResultDao(): GameResultDao

    companion object {
        @Volatile
        private var INSTANCE: AppDatabase? = null

        fun getInstance(context: Context): AppDatabase {
            return INSTANCE ?: synchronized(this) {
                // Создаем базу с помощью миграции (1)
                val instance = Room.databaseBuilder(
                    context.applicationContext,
                    AppDatabase::class.java,
                    "game_database"  // имя файла БД
                ).build()
                INSTANCE = instance
                instance
            }
        }
    }
}