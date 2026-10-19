# The download queue

`download-queue.sh` on osprey pulls model weights into harbor's `archive` share. osprey is the
only machine with write access to the archive, so every download goes through it.

## Using it

```
download-queue.sh add <org>/<repo> [<file pattern>]
download-queue.sh list
download-queue.sh run
```

`run` takes one item at a time, in order. Each item downloads to `archive/.incoming/` first and
moves into place only when every file's checksum matches the source's, so a half-finished
download never appears as a model folder.

## Limits

- One download at a time. Two in parallel saturated harbor's 10G link and made the GPU boxes'
  model loads crawl.
- Bandwidth capped at 80 MB/s during the day (07:00-23:00) and uncapped at night.
- A download larger than the free space on the archive is refused before it starts.

## After a download

The script writes the source repo into the folder's `.hf-repo` file and posts a message to the
lab channel with the folder name and size.

## When it fails

A failed item stays at the head of the queue with its error. `download-queue.sh run` retries it;
`download-queue.sh drop <n>` removes it.
