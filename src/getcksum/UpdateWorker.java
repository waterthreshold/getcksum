package getcksum;

import java.io.BufferedInputStream;
import java.io.File;
import java.io.FileInputStream;
import java.util.List;
import javax.swing.JButton;
import javax.swing.JFrame;
import javax.swing.JOptionPane;
import javax.swing.JProgressBar;
import javax.swing.JTextField;
import javax.swing.SwingWorker;

public class UpdateWorker extends SwingWorker<String, Integer> {
    private final JFrame frame;
    private final File targetFile;
    private final JProgressBar progressBar;
    private final JTextField checksumField;
    private final JButton okButton;

    public UpdateWorker(
            JFrame frame,
            File targetFile,
            JProgressBar progressBar,
            JTextField checksumField,
            JButton okButton) {
        this.frame = frame;
        this.targetFile = targetFile;
        this.progressBar = progressBar;
        this.checksumField = checksumField;
        this.okButton = okButton;
    }

    @Override
    protected String doInBackground() throws Exception {
        long totalBytes = Math.max(1L, targetFile.length());
        long processedBytes = 0L;
        long sum = 0L;
        byte[] buf = new byte[8192];
        int lastPublished = -1;

        try (BufferedInputStream bis = new BufferedInputStream(new FileInputStream(targetFile))) {
            int bytesRead;
            while ((bytesRead = bis.read(buf)) != -1) {
                for (int i = 0; i < bytesRead; i++) {
                    sum += (buf[i] & 0xFF);
                }
                processedBytes += bytesRead;
                int pct = (int) Math.min(100L, (processedBytes * 100L) / totalBytes);
                if (pct != lastPublished) {
                    publish(pct);
                    lastPublished = pct;
                }
            }
        }

        return String.format("0X%08X", sum & 0xFFFFFFFFL);
    }

    @Override
    protected void process(List<Integer> chunks) {
        int latestProgress = chunks.get(chunks.size() - 1);
        progressBar.setValue(latestProgress);
    }

    @Override
    protected void done() {
        okButton.setEnabled(true);
        try {
            String result = get();
            checksumField.setText(result);
            progressBar.setValue(100);
        } catch (Exception ex) {
            progressBar.setValue(0);
            JOptionPane.showMessageDialog(
                    frame,
                    "Failed to calculate checksum: " + ex.getMessage(),
                    "Checksum Error",
                    JOptionPane.ERROR_MESSAGE);
        }
    }
}

