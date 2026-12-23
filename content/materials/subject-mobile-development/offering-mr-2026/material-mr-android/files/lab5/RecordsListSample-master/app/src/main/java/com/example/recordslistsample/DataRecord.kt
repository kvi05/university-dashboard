package com.example.recordslistsample
import androidx.room.ColumnInfo
import androidx.room.Entity
import androidx.room.PrimaryKey
import java.util.Date


@Entity( tableName = "game_records" )
data class DataRecord(
    @PrimaryKey(autoGenerate = true)
    val id: Long = 0,
    @ColumnInfo(name = "playerName")
    val playerName: String = "",
    val score: Int = 0,
    val date: String = "",
)
