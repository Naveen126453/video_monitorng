package com.example.videoviewer.model;

import org.bson.types.Binary;
import org.springframework.data.annotation.Id;
import org.springframework.data.mongodb.core.mapping.Document;

import java.util.Date;

@Document("frames")
public class FrameDocument {
    @Id
    private String id;
    private Date timestamp;
    private String event;
    private Binary frame;

    public String getId() { return id; }
    public void setId(String id) { this.id = id; }

    public Date getTimestamp() { return timestamp; }
    public void setTimestamp(Date timestamp) { this.timestamp = timestamp; }

    public String getEvent() { return event; }
    public void setEvent(String event) { this.event = event; }

    public Binary getFrame() { return frame; }
    public void setFrame(Binary frame) { this.frame = frame; }
}
