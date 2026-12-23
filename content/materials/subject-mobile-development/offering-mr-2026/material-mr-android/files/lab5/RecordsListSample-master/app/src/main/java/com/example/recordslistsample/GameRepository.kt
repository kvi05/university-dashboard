package com.example.recordslistsample

import kotlinx.coroutines.flow.Flow

class GameRepository(
    private val gameResultDao: GameResultDao
) {
    suspend fun addGameResult(name: String, score: Int): Long
    {
        val Result = DataRecord(
            playerName = name,
            score = score
        )
        return gameResultDao.insert(Result)
    }

    fun getSortedList(): Flow<List<DataRecord>> {
        return gameResultDao.getRecordsTable()
    }

    fun getTop10(): List<DataRecord> {
        return gameResultDao.getTopRecords(10)
    }

    fun  clearAll() {
        gameResultDao.clearAll()
    }




}