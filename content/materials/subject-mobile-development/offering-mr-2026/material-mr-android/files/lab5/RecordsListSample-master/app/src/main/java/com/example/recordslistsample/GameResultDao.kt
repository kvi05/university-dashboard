package com.example.recordslistsample

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.Query
import kotlinx.coroutines.flow.Flow
import com.example.recordslistsample.DataRecord
@Dao
interface GameResultDao {
    @Insert
    suspend fun insert(dataRecord: DataRecord): Long

    @Query(value = "SELECT * from game_records ORDER BY score DESC")
    fun getRecordsTable(): Flow<List<DataRecord>>

    @Query(value = "SELECT * from game_records ORDER BY score DESC LIMIT :limit")
    fun getTopRecords(limit: Int): List<DataRecord>

    @Query(value = "DELETE from game_records")
    fun  clearAll()


}