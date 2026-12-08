package getcksum;

//import java.awt.BorderLayout;
//import java.awt.Container;
import java.awt.GridLayout;
//import java.awt.TextField;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
//import java.io.File;
import java.io.FileNotFoundException;
import java.io.IOException;

//import javax.swing.BorderFactory;
import javax.swing.GroupLayout;
import javax.swing.JButton;
import javax.swing.JFileChooser;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JProgressBar;
//import javax.swing.border.Border;
import javax.swing.filechooser.FileNameExtensionFilter;
import javax.swing.JTextField;


public class Main {

	public static void main(String[] args) throws IOException {
		// TODO Auto-generated method stub
		//-------------------Component---------------
		JFrame f = new JFrame("ChkSum"); 
		//JFileChooser chooser = new JFileChooser();
		JButton button = new JButton("File"); 
		JButton OK_button = new JButton("OK");
		JLabel label=new JLabel("");
		JTextField pathFiled =new JTextField(18);; 
		JTextField checksumField = new JTextField(18);
		checksumField.setEditable(false);
		JPanel panel = new JPanel();
		JPanel panel1 = new JPanel();
		JPanel panel2 = new JPanel();
		JProgressBar progressBar = new JProgressBar();
		//Chksum chk ;
		//String filePath = null;
		//-------------------Component---------------
		
		//-----action listener--------------------
		button.addActionListener(new ActionListener() {
	    public void actionPerformed(ActionEvent ae) {
		        JFileChooser chooser = new JFileChooser();
		        chooser.setFileSelectionMode(JFileChooser.FILES_ONLY);
		        FileNameExtensionFilter filter = new FileNameExtensionFilter("*.bin", "bin");
		        chooser.setFileFilter(filter);

		        int option = chooser.showOpenDialog(f);
		        if (option == JFileChooser.APPROVE_OPTION && chooser.getSelectedFile() != null) {
		            pathFiled.setText(chooser.getSelectedFile().getAbsolutePath());
		            checksumField.setText("");
		        }
		    }
		});
		OK_button.addActionListener(new ActionListener() {
			public void actionPerformed(ActionEvent ae)  
			{ 
				String rawPath = pathFiled.getText().trim();
				if (rawPath.isEmpty()) {
				    javax.swing.JOptionPane.showMessageDialog(
				            f,
				            "Please select a file before clicking OK.",
				            "No File Selected",
				            javax.swing.JOptionPane.WARNING_MESSAGE);
				    return;
				}

				java.io.File targetFile = new java.io.File(rawPath);
				if (!targetFile.isFile()) {
				    javax.swing.JOptionPane.showMessageDialog(
				            f,
				            "File does not exist or is not a regular file.",
				            "Invalid File",
				            javax.swing.JOptionPane.ERROR_MESSAGE);
				    return;
				}

				OK_button.setEnabled(false);
				checksumField.setText("");
				progressBar.setValue(0);

				UpdateWorker updateWorker = new UpdateWorker(f, targetFile, progressBar, checksumField, OK_button);
				updateWorker.execute();
		        
			} 
		});
		//-----action listener--------------------
		GroupLayout layout = new GroupLayout(panel);
		layout.setAutoCreateGaps(true);
	    layout.setVerticalGroup(layout.createSequentialGroup()
	            .addComponent(button)
	            .addGroup(layout.createSequentialGroup()
	               .addGroup(layout.createParallelGroup(
	                  GroupLayout.Alignment.LEADING)
	                  .addComponent(pathFiled)
	                 
	               )
	            )    );
	   GroupLayout layout1 = new GroupLayout(panel2);
		layout.setAutoCreateGaps(true);
	    layout1.setVerticalGroup(layout1.createSequentialGroup()
	    		.addComponent(label)
	            .addGroup(layout1.createSequentialGroup()
	               .addGroup(layout1.createParallelGroup(
	                  GroupLayout.Alignment.LEADING)
	            		   .addComponent(checksumField).addComponent(OK_button))
	                 
	               
	            )    );
		
	//	c.setLayout(layout);
		//layout.setAutoCreateGaps(true);
		//layout.setAutoCreateContainerGaps(true);
		
	   
		
	//	f.add (OK_button);
		
		f.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);  
        //Container content = f.getContentPane();  
          
        progressBar.setValue(0);  
        progressBar.setStringPainted(true);  
        //Border border = BorderFactory.createTitledBorder("Reading...");  
        //progressBar.setBorder(border);  
        //content.add(progressBar, BorderLayout.SOUTH);  
        f.add (progressBar);
        
        //chk =new Chksum(filePath);
        
        label.setText("Checksum");
        panel1.setLayout(new GridLayout(3,1));
	    panel1.add(panel);
	    panel1.add(panel2);
	    panel1.add(progressBar);
		f.add (panel1);
       // f.add(label);
        f.setSize(395, 149);
        f.setLocationRelativeTo(null);
        f.setVisible(true);  
        
        
	}

}
